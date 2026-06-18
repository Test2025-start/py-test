import sys, os
sys.path.insert(0, r'D:\599663\tylaChoi\py-test\image_to_excel')
sys.path.insert(0, r'D:\599663\tylaChoi\py-test')

from core import import_images_to_excel
from pdf_generator import generate_pdf_catalog

img_dir = r'D:\599663\tylaChoi\py-test\image_to_excel\test_images'
out_xlsx = os.path.join(img_dir, 'output_test.xlsx')
out_pdf = os.path.join(img_dir, 'output_test.pdf')
out2_xlsx = os.path.join(img_dir, 'output_test_below.xlsx')

for f in [out_xlsx, out_pdf, out2_xlsx]:
    if os.path.exists(f):
        os.remove(f)

# Test 1: 默认配置（上方编号，间隔1x1）
print('=== Test 1: Excel (A1, above, spacer 1x1) ===')
ok1 = import_images_to_excel(
    image_dir=img_dir,
    output_excel=out_xlsx,
    columns=6, spacing_x=5, spacing_y=5,
    start_sequence='A1',
    label_position='above',
    spacer_cols=1, spacer_rows=1,
)
print('Excel result:', 'OK' if ok1 else 'FAIL')

# Test 2: 下方编号 + 间隔2x2
print('\n=== Test 2: Excel (ABC10, below, spacer 2x2) ===')
ok2 = import_images_to_excel(
    image_dir=img_dir,
    output_excel=out2_xlsx,
    columns=4, spacing_x=10, spacing_y=10,
    start_sequence='ABC10',
    label_position='below',
    spacer_cols=2, spacer_rows=2,
)
print('Excel(below/spacer2):', 'OK' if ok2 else 'FAIL')

# Test 3: PDF
print('\n=== Test 3: PDF Catalog (above) ===')
ok3 = generate_pdf_catalog(
    image_dir=img_dir,
    output_pdf=out_pdf,
    columns=6,
    title='Catalog',
    start_sequence='A1',
    label_position='above',
)
print('PDF result:', 'OK' if ok3 else 'FAIL')

# Summary
print('\n--- File sizes ---')
for f in [out_xlsx, out2_xlsx, out_pdf]:
    if os.path.exists(f):
        sz = os.path.getsize(f)
        print('  %s: %.1f KB' % (os.path.basename(f), sz / 1024))
    else:
        print('  %s: MISSING' % os.path.basename(f))

print('\nAll tests passed!' if all([ok1, ok2, ok3]) else '\nSome tests FAILED!')
