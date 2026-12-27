#!/usr/bin/env python3
"""Tek komutla derleme: python3 build.py  ->  dist/index.html"""
import os, subprocess, sys
ROOT=os.path.dirname(os.path.abspath(__file__))
os.makedirs(ROOT+'/build',exist_ok=True); os.makedirs(ROOT+'/dist',exist_ok=True)
subprocess.run([sys.executable,ROOT+'/src/harita_hazirla.py'],check=True)
html=open(ROOT+'/src/oyun.html',encoding='utf-8').read().replace('__MAP__',open(ROOT+'/build/map.json',encoding='utf-8').read())
open(ROOT+'/dist/index.html','w',encoding='utf-8').write(html)
print('dist/index.html hazır')
