import sys, os
sys.path.insert(0, r'D:\599663\tylaChoi\py-test\image_to_excel')
sys.path.insert(0, r'D:\599663\tylaChoi\py-test')

from core import import_images_to_excel
from pdf_generator import generate_pdf_catalog

img_dir = r'D:\599663\tylaChoi\py-test\image_to_excel\test_images'
out_xlsx = r'D:\599663\tylaChoi\py-test\image_to_excel\test_images\output_test.xlsx'
out_pdf = r'D:\599663\tylaChoi\py-test\image_to_excel\test_images\output_test.pdf'

for f in [out_xlsx, out_pdf]:
    if os.path.exists(f):
        os.remove(f)

# Test Excel
print('=== Test Excel (start_seq=A19) ===')
ok = import_images_to_excel(
    image_dir=img_dir,
    output_excel=out_xlsx,
    columns=6,
    spacing_x=5, spacing_y=5,
    start_sequence="A19",
)
print(f'Excel: {"OK" if ok else "FAIL"}')

# Test PDF
print('\n=== Test PDF (title=Catalog, start_seq=A19) ===')
ok2 = generate_pdf_catalog(
    image_dir=img_dir,
    output_pdf=out_pdf,
    columns=6,
    title='Catalog',
    start_sequence="A19",
)
print(f'PDF: {"OK" if ok2 else "FAIL"}')

# Verify
print()
for f in [out_xlsx, out_pdf]:
    size = os.path.getsize(f) if os.path.exists(f) else 0
    print(f'{os.path.basename(f)}: {size/1024:.1f} KB')
