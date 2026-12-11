import datetime
import os
import sys
import subprocess
import requests
# https://molbiol-tools.ca/Amino_acid_abbreviations.htm
protein_conversion = {
    "Ala": 	"A",
    "Arg": 	"R",
    "Asn": 	"N",
    "Asp": 	"D",
    "Asx": 	"B",
    "Cys": 	"C",
    "Glu": 	"E",
    "Gln": 	"Q",
    "Glx": 	"Z",
    "Gly": 	"G",
    "His": 	"H",
    "Ile": 	"I",
    "Leu": 	"L",
    "Lys": 	"K",
    "Met": 	"M",
    "Phe": 	"F",
    "Pro": 	"P",
    "Ser": 	"S",
    "Thr": 	"T",
    "Trp": 	"W",
    "Tyr": 	"Y",
    "Val": 	"V",
    "Ter":  "*",
}

def get_pdot_abbreviation(pdot: str):
    for full, abbr in protein_conversion.items():
        pdot = pdot.replace(full, abbr)
    return pdot

rev_compl_dic = {
    "c": "g",
    "C": "G",
    "g": "c",
    "G": "C",
    "t": "a",
    "T": "A",
    "A": "T",
    "a": "t",
}

def reverse_complement(input: str):
    return "".join([rev_compl_dic[c] for c in input])

def relative_path(path: str) -> str:
    """
    Paths are different from within a PyInstaller package, this function figures that out
    https://pyinstaller.org/en/stable/runtime-information.html#run-time-information
    """
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, path)
    else:
        return os.path.join(".", path)

def get_release_tag() -> str:
    tag = ""
    try:
        result = subprocess.run(['git', 'describe', '--tags'], stdout=subprocess.PIPE)
        tag = result.stdout.decode().strip()
    except FileNotFoundError:
        url = "https://api.github.com/repos/ErasmusMC-Bioinformatics/molclass/releases/latest"
        resp = requests.get(url)
        resp.raise_for_status()
        json = resp.json()
        tag = json["tag_name"]
    # the tags were 1.2.10 and are now v1.3.0, the page already writes the v in front
    return tag.removeprefix("v")

def get_release_year():
    try:
        result = subprocess.run(['git', 'log', '-1', "--format=%cd", "--date=format:%Y"], stdout=subprocess.PIPE)
        year = int(result.stdout.decode().strip())
    except (FileNotFoundError, ValueError):
        year = datetime.datetime.now().year
    return year
