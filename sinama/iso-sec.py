#!/usr/bin/python3
"""Yayınlanabilir en yeni ISO'nun çalıştırma numarasını yazar.
Derleme ve kurulum testleri geçmiş olmalı. Takılan kurulum ya da kurulu sistem testi varsa, sonradan yalnız test dosyaları
değişerek yeniden koşturulup geçmiş olmalı: yoksa o ISO seçilmez."""
import json
import os
import subprocess
import sys

DEPO, DAL = os.environ["GITHUB_REPOSITORY"], "ubuntu-26.04"


def api(yol):
    return json.loads(subprocess.run(["gh", "api", f"repos/{DEPO}/{yol}"], capture_output=True, text=True, check=True).stdout)


def isler(no):
    return {j["name"].split(" / ")[-1]: j["conclusion"] for j in api(f"actions/runs/{no}/jobs?per_page=100")["jobs"]}


def kosular(dosya):
    return api(f"actions/workflows/{dosya}/runs?branch={DAL}&per_page=15")["workflow_runs"]


def yalniz_test(a, b):
    return a == b or all(f["filename"].startswith(("sinama/", ".github/")) for f in api(f"compare/{a}...{b}").get("files", [{"filename": "?"}]))


for k in kosular("iso.yml"):
    if k["status"] != "completed":
        continue
    d = isler(k["id"])
    eksik = {a for a, s in d.items() if s != "success"}
    if d.get("iso") != "success" or not any(a.startswith("senaryo") for a in d) or any(not a.startswith(("senaryo", "sina (")) for a in eksik):
        continue
    for t in kosular("guncelleme.yml") + kosular("sina.yml") if eksik else ():
        if t["created_at"] > k["created_at"] and t["status"] == "completed" and yalniz_test(k["head_sha"], t["head_sha"]):
            eksik -= {a for a, s in isler(t["id"]).items() if s == "success"}
    if not eksik:
        print(k["id"])
        break
    print(f"{k['id']} atlandı, geçmeyen: {', '.join(sorted(eksik))}", file=sys.stderr)
