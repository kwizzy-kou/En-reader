# -*- coding: utf-8 -*-
"""生成一个文字层正确（标准 Helvetica 编码）的示例英文 PDF，用于验证选词功能。"""
import os


def esc(s):
    return s.replace('\\', r'\\').replace('(', r'\(').replace(')', r'\)')


def build_pdf(lines, out='demo.pdf'):
    font_size = 18
    leading = 26
    x = 72
    y = 740

    ops = []
    ops.append(f'BT')
    ops.append(f'/F1 {font_size} Tf')
    ops.append(f'{leading} TL')
    ops.append(f'{x} {y} Td')
    for i, line in enumerate(lines):
        ops.append(f'({esc(line)}) Tj')
        ops.append('T*')
    ops.append('ET')
    stream = '\n'.join(ops).encode('latin-1')

    objs = []
    objs.append(b'<< /Type /Catalog /Pages 2 0 R >>')
    objs.append(b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>')
    objs.append(
        f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] '
        f'/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>'.encode('latin-1')
    )
    objs.append(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    objs.append(b'<< /Length ' + str(len(stream)).encode('latin-1') + b' >>\nstream\n' + stream + b'\nendstream')

    out_bytes = bytearray(b'%PDF-1.4\n')
    offsets = []
    for i, obj in enumerate(objs, start=1):
        offsets.append(len(out_bytes))
        out_bytes += f'{i} 0 obj\n'.encode('latin-1')
        out_bytes += obj + b'\nendobj\n'

    xref_pos = len(out_bytes)
    out_bytes += f'xref\n0 {len(objs)+1}\n'.encode('latin-1')
    out_bytes += b'0000000000 65535 f \n'
    for off in offsets:
        out_bytes += f'{off:010d} 00000 n \n'.encode('latin-1')
    out_bytes += f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n'.encode('latin-1')

    with open(out, 'wb') as f:
        f.write(out_bytes)
    print('wrote', out, len(out_bytes), 'bytes')


LINES = [
    'Mary Queen of Scots',
    '',
    'The young queen was beautiful and brave.',
    'She loved to read a good book every day.',
    '',
    'The computer and the telephone were new.',
    'People traveled across the water by ship.',
    '',
    'She ran quickly through the garden,',
    'and the children followed her with joy.',
]

if __name__ == '__main__':
    build_pdf(LINES)
