import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(ROOT, "deploy", ".env")
BASE = "https://legal.agreements.diallux-ai.com"

def env():
    d = {}
    for line in open(ENV_PATH):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d

def artifacts(*p):
    path = os.path.join(ROOT, "tests", "artifacts", *p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path
