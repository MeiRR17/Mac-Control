#!/usr/bin/env python3
"""Local, read-only-first macOS control."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parent
PROFILE_FILE = ROOT / "config/profiles.json"
WISPR = Path.home() / "Library/Application Support/Wispr Flow/config.json"
CATEGORIES = {".pdf":"Documents",".docx":"Documents",".pptx":"Slides",".xlsx":"Spreadsheets",".zip":"Archives",".dmg":"Installers",".png":"Images",".jpg":"Images",".jpeg":"Images",".wav":"Audio",".mp3":"Audio",".mp4":"Video"}

def run(args):
    return subprocess.run(args, capture_output=True, text=True, timeout=10, check=True).stdout.strip()

def status():
    disk = shutil.disk_usage(Path.home())
    result = {"os":platform.system(),"release":platform.mac_ver()[0] or platform.release(),"architecture":platform.machine(),"disk_free_gib":round(disk.free/2**30,2),"tools":{x:bool(shutil.which(x)) for x in ("git","python3","brew","gh")}}
    if platform.system()=="Darwin":
        result["ram_gib"] = int(run(["/usr/sbin/sysctl","-n","hw.memsize"]))/2**30
        result["swap"] = run(["/usr/sbin/sysctl","-n","vm.swapusage"])
        result["wispr_running"] = subprocess.run(["/usr/bin/pgrep","-f","^/Applications/Wispr Flow.app/Contents/MacOS/Wispr Flow"],stdout=subprocess.DEVNULL).returncode==0
    return result

def wispr_status(path=WISPR):
    if not path.is_file():
        return {"available":False}
    data=json.loads(path.read_text())
    user=data["prefs"]["user"]; cache=data["prefs"]["cache"]["splitKeybinds"]
    return {"available":True,"hide_dock":user.get("hideAppInDock") is True,"open_at_login":user.get("openAtLogin") is True,"shortcut_correct":{k for k,v in user["shortcuts"].items() if v=="ptt"}=={"2+58+59"},"cache_correct":[v["shortcut"] for v in cache if v["value"]=="ptt"]==[[2,58,59]]}

def profile_plan(path,name):
    profiles=json.loads(path.read_text())
    apps=profiles[name]
    if not isinstance(apps,list) or any(not isinstance(a,str) or not a.strip() or a.startswith("-") or "/" in a or "\\x00" in a for a in apps):
        raise ValueError("Profile must contain application names, not paths or flags")
    return list(dict.fromkeys(apps))

def apply_profile(apps):
    if platform.system()!="Darwin":
        raise RuntimeError("macOS required")
    for app in apps:
        run(["/usr/bin/open","-a",app])

def downloads_plan(path):
    counts=Counter()
    for p in path.iterdir():
        if p.is_file() and not p.is_symlink() and not p.name.startswith("."):
            counts[CATEGORIES.get(p.suffix.lower(),"Unclassified")]+=1
    return dict(sorted(counts.items()))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--config",type=Path,default=PROFILE_FILE)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("status")
    w=sub.add_parser("wispr"); w.add_argument("action",choices=["status"])
    pr=sub.add_parser("profile"); pr.add_argument("name"); pr.add_argument("--apply",action="store_true")
    dl=sub.add_parser("downloads-plan"); dl.add_argument("--directory",type=Path,default=Path.home()/"Downloads")
    a=p.parse_args()
    try:
        if a.command=="status": result=status()
        elif a.command=="wispr": result=wispr_status()
        elif a.command=="profile":
            apps=profile_plan(a.config,a.name)
            if a.apply: apply_profile(apps)
            result={"profile":a.name,"apps":apps,"applied":a.apply}
        else: result={"dry_run":True,"categories":downloads_plan(a.directory)}
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,subprocess.SubprocessError) as e:
        print("Operation failed: "+type(e).__name__,file=sys.stderr); return 1
    return 0
if __name__=="__main__":
    sys.exit(main())
