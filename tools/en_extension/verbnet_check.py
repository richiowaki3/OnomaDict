# -*- coding: utf-8 -*-
"""
verbnet_check.py — Optional verification of lexicon VerbNet annotations against a local
VerbNet 3.x XML release placed in data/en/sources/raw/verbnet/ (git-ignored; download it
yourself — VerbNet 3.0 License requires its copyright notice on all copies).

If the directory is absent, annotations keep their manual status (candidate_unverified /
lookup_pending). If present: a candidate class that lists the word as MEMBER becomes
'verified'; otherwise it becomes 'mismatch' and the classes that do contain the word are
reported. Predicate names are NOT rewritten (the normalised vocabulary is project-defined).
"""
import xml.etree.ElementTree as ET

from en_common import ROOT

VN_DIR = ROOT / "data/en/sources/raw/verbnet"


def load_verbnet():
    if not VN_DIR.is_dir():
        return None
    members = {}

    def walk(node, cls_id):
        cid = node.get("ID", cls_id)
        for m in node.iter("MEMBER"):
            members.setdefault(m.get("name", "").lower(), set()).add(cid)
        for sub in node.findall("./SUBCLASSES/VNSUBCLASS"):
            walk(sub, cid)

    for xml in sorted(VN_DIR.glob("*.xml")):
        try:
            root = ET.parse(xml).getroot()
        except ET.ParseError:
            continue
        if root.tag == "VNCLASS":
            walk(root, root.get("ID"))
    return members


def check(word, candidate, status, members):
    """-> (status, classes_found)"""
    if members is None or status == "not_applicable":
        return status, None
    found = sorted(members.get(word.lower(), ()))
    if candidate and any(c == candidate or c.startswith(candidate + "-") for c in found):
        return "verified", found
    if candidate:
        return "mismatch", found
    return ("lookup_pending" if not found else "candidate_unverified"), found


if __name__ == "__main__":
    m = load_verbnet()
    print("VerbNet not present: annotations keep manual status" if m is None else f"{len(m)} members loaded")
