"""Real Poppler extraction from a deterministic, synthetic two-page PDF."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def synthetic_pdf(path):
    # Minimal PDF fixture with actual text objects, page tree, and byte offsets.
    streams = [b'BT /F1 12 Tf 72 720 Td (First page contains unrelated synthetic evidence.) Tj ET',
               b'BT /F1 12 Tf 72 720 Td (One two three four five six seven eight nine ten eleven twelve) Tj '
               b'0 -20 Td (real ending.) Tj ET']
    objects = [b'<< /Type /Catalog /Pages 2 0 R >>',
               b'<< /Type /Pages /Kids [4 0 R 6 0 R] /Count 2 >>',
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    for number, stream in zip((5, 7), streams):
        objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {number} 0 R >>'.encode())
        objects.append(f'<< /Length {len(stream)} >>\nstream\n'.encode() + stream + b'\nendstream')
    data = bytearray(b'%PDF-1.4\n')
    offsets = [0]
    for index, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f'{index} 0 obj\n'.encode() + obj + b'\nendobj\n')
    xref = len(data)
    data.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
    for offset in offsets[1:]:
        data.extend(f'{offset:010d} 00000 n \n'.encode())
    data.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
    path.write_bytes(data)


@unittest.skipUnless(shutil.which('pdftotext') and shutil.which('pdfinfo'), 'Poppler required')
class RealPDFQuotes(unittest.TestCase):
    def test_real_pdf_quotes(self):
        with tempfile.TemporaryDirectory() as folder:
            pdf = Path(folder) / 'synthetic.pdf'
            synthetic_pdf(pdf)
            cases = [
                ('First page contains unrelated synthetic evidence', '1'),
                ('one two three four five six seven eight nine ten eleven twelve real ending', '2'),
                ('ONE, two three four five six seven eight nine ten eleven twelve real ending!', '2'),
                ('one two three four five six seven eight nine ten eleven twelve fabricated ending', 'not-found'),
                ('ding', 'not-found'), ('... !!!', 'not-found'),
                ('evidence One two', 'not-found'),
            ]
            for quote, expected in cases:
                with self.subTest(quote=quote):
                    result = subprocess.run(['bash', str(ROOT / '.claude/skills/niw-federal-evidence-harvester/scripts/pdf-locate-quote.sh'), str(pdf), quote],
                                            capture_output=True, text=True, timeout=10, env={**os.environ, 'LC_ALL': 'C'})
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), expected)
            pdf.write_bytes(b'%PDF-1.4\nbroken')
            result = subprocess.run(['bash', str(ROOT / '.claude/skills/niw-federal-evidence-harvester/scripts/pdf-locate-quote.sh'), str(pdf), 'one two'], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.stdout.strip(), 'not-a-pdf')


if __name__ == '__main__':
    unittest.main(verbosity=2)
