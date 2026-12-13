"""Replace selected native PPTX slides while retaining destination notes."""
import argparse
import hashlib
import posixpath as path
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET

RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
PRES = "ppt/presentation.xml"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(file):
    with ZipFile(file) as z:
        require(len(z.namelist()) == len(set(z.namelist())), "Duplicate part")
        return {name: z.read(name) for name in z.namelist()}


def xml(parts, name):
    return ET.fromstring(parts[name], ET.XMLParser(resolve_entities=False, no_network=True))


def encode(el):
    return ET.tostring(el, encoding="UTF-8", xml_declaration=True)


def rels(name):
    return path.join(path.dirname(name), "_rels", path.basename(name) + ".rels")


def resolve(name, rel):
    return path.normpath(path.join(path.dirname(name), rel.get("Target"))).lstrip("/")


def order(parts):
    links = {r.get("Id"): resolve(PRES, r) for r in xml(parts, rels(PRES))}
    root = xml(parts, PRES)
    size = root.find("{*}sldSz")
    return (size.get("cx"), size.get("cy")), [
        links[s.get(RID)] for s in root.find("{*}sldIdLst")]


def freeze(slide, theme):
    colors = {ET.QName(e).localname: e[0].get("val")
              for e in theme.find(".//{*}clrScheme") if len(e) and e[0].tag.endswith("}srgbClr")}
    for e in slide.findall(".//{*}schemeClr"):
        key = e.get("val")
        require(key in colors, "Unsupported theme color " + key)
        e.tag = e.tag.replace("schemeClr", "srgbClr")
        e.set("val", colors[key])
    for e in slide.iter():
        font = e.get("typeface", "")
        if not font.startswith("+"):
            continue
        family, script = font.split("-")
        block = theme.find(".//{*}" + {"+mn": "minorFont", "+mj": "majorFont"}[family])
        node = block.find("{*}" + {"lt": "latin", "ea": "ea", "cs": "cs"}[script])
        face = node.get("typeface")
        if not face and script == "ea":
            hans = block.find("{*}font[@script='Hans']")
            face = hans.get("typeface") if hans is not None else None
        e.set("typeface", face or block.find("{*}latin").get("typeface"))


def merge(base, sample, output, pages):
    dest, src = read(base), read(sample)
    size, slides = order(dest)
    other, samples = order(src)
    require(size == other, "Canvas mismatch")
    require(len(samples) == len(pages) == len(set(pages)), "Map every sample once")
    require(all(1 <= i <= len(slides) for i in pages), "Invalid destination page")
    themes = [xml(src, p) for p in src if p.startswith("ppt/theme/theme") and p.endswith(".xml")]
    require(themes and len({ET.tostring(t.find(".//{*}themeElements")) for t in themes}) == 1,
            "Need one consistent sample theme")
    types = xml(dest, "[Content_Types].xml")
    mime = {e.get("Extension"): e.get("ContentType") for e in types}
    for index, name in zip(pages, samples):
        target = slides[index - 1]
        slide = xml(src, name)
        require(slide.find(".//{*}ph") is None, "Placeholder depends on layout")
        require(slide.find(".//{*}bg") is not None, "Set explicit sample background")
        freeze(slide, themes[0])
        slide.attrib.pop("show", None)
        old = xml(dest, target)
        if old.get("show") is not None:
            slide.set("show", old.get("show"))
        links = xml(dest, rels(target))
        for link in list(links):
            kind = link.get("Type").split("/")[-1]
            if kind == "image":
                links.remove(link)
            else:
                require(kind in ("slideLayout", "notesSlide"), "Complex destination " + kind)
        used = {r.get("Id") for r in links}
        mapping = {}
        for link in xml(src, rels(name)):
            kind = link.get("Type").split("/")[-1]
            if kind in ("slideLayout", "notesSlide"):
                continue
            require(kind == "image" and link.get("TargetMode") != "External", "Unsupported " + kind)
            data = src[resolve(name, link)]
            ext = "png" if data.startswith(b"\x89PNG") else "jpeg" if data.startswith(b"\xff\xd8") else None
            require(ext and mime.get(ext, "image/" + ext) == "image/" + ext, "Unsupported image")
            if ext not in mime:
                ET.SubElement(types, "{%s}Default" % ET.QName(types).namespace,
                              Extension=ext, ContentType="image/" + ext)
                mime[ext] = "image/" + ext
                dest["[Content_Types].xml"] = encode(types)
            asset = "ppt/media/review-" + hashlib.sha256(data).hexdigest() + "." + ext
            require(asset not in dest or dest[asset] == data, "Media collision")
            dest[asset] = data
            rid = "rReview" + str(len(mapping))
            while rid in used:
                rid += "x"
            used.add(rid)
            mapping[link.get("Id")] = rid
            link.set("Id", rid)
            link.set("Target", "/" + asset)
            links.append(link)
        for e in slide.iter():
            for k, value in list(e.attrib.items()):
                if k.startswith(RID[:-2]):
                    require(value in mapping, "Unknown relationship " + value)
                    e.set(k, mapping[value])
        ids = {e.get("id") for e in slide.findall(".//{*}cNvPr")}
        require(all(e.get("spid") in ids for e in slide.findall(".//{*}spTgt")), "Animation target missing")
        dest[target], dest[rels(target)] = encode(slide), encode(links)
    stream = BytesIO()
    with ZipFile(stream, "w", ZIP_DEFLATED) as z:
        for key, value in dest.items():
            z.writestr(key, value)
    require(read(stream) == dest, "Archive round trip failed")
    with Path(output).open("xb") as f:
        f.write(stream.getvalue())
    print(f"{len(slides)} slides, replaced {pages}, retained base notes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("base", "sample", "output"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("pages", nargs="+", type=int)
    merge(**vars(parser.parse_args()))
