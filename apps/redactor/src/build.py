# -*- coding: utf-8 -*-
"""构建脚本：
   1) 把 pdf.js 与「一页信息图说明」内联进 shell.html → 单文件工具
   2) 单独生成可打印的说明页（复用同一份 help.html，避免两处漂移）
"""
import io
import os

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(BASE, '..'))


def read(p):
    with io.open(p, 'r', encoding='utf-8') as f:
        return f.read()


def write(p, s):
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(s)


shell = read(os.path.join(BASE, 'shell.html'))
lib = read(os.path.join(BASE, 'pdf.min.js'))
worker = read(os.path.join(BASE, 'pdf.worker.min.js'))
helpfrag = read(os.path.join(BASE, 'help.html'))
import base64
sample = base64.b64encode(open(os.path.join(BASE, 'sample.pdf'), 'rb').read()).decode()

for name, src in (('lib', lib), ('worker', worker), ('help', helpfrag)):
    if '</script' in src.lower():
        raise SystemExit('FATAL: %s 含有 </script，不能直接内联' % name)

for mark in ('/*__PDFJS_LIB__*/', '/*__PDFJS_WORKER__*/', '<!--__HELP__-->', '<!--__SAMPLE__-->'):
    if mark not in shell:
        raise SystemExit('FATAL: shell 缺少占位符 %s' % mark)

# ---------- 1. 单文件工具 ----------
tool = (shell
        .replace('/*__PDFJS_LIB__*/', lib)
        .replace('/*__PDFJS_WORKER__*/', worker)
        .replace('<!--__HELP__-->', helpfrag)
        .replace('<!--__SAMPLE__-->', sample))
out_tool = os.path.join(ROOT, '裁判文书脱敏工具.html')
write(out_tool, tool)

# ---------- 2. 可打印的说明页 ----------
page = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>裁判文书脱敏工具 · 一页说明</title>
<style>
@page{size:A4;margin:0}
html,body{margin:0;padding:0;background:#E9EBEE}
.wrap{display:flex;justify-content:center;padding:10mm 0}
.sheetbox{background:#fff;box-shadow:0 4px 24px rgba(0,0,0,.14)}
@media print{
  html,body{background:#fff}
  .wrap{padding:0;display:block}
  .sheetbox{box-shadow:none}
}
</style>
</head>
<body><div class="wrap"><div class="sheetbox">__HELP__</div></div></body>
</html>
'''
out_help = os.path.join(ROOT, '使用说明.html')
write(out_help, page.replace('__HELP__', helpfrag))

print('OK  tool ->', out_tool)
print('    size: %.2f MB' % (len(tool.encode('utf-8')) / 1048576.0))
print('OK  help ->', out_help)
print('    size: %.1f KB' % (len(helpfrag.encode('utf-8')) / 1024.0))
