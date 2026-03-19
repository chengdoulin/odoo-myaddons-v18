import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
import os

# 缺少联系人的公司列表
missing_contacts_companies = [
    "4ST SOLUTIONS GMBH",
    "ALIMENTOS Y TURISMO S.A. DE C.V.",
    "ALTURISA GUATEMALA S.A",
    "AWNI & BASHAR SHAKER CO., LTD.",
    "ALHAJERY GENERAL TRADING AND CONTRA",
    "ARTITALIA GROUP",
    "BLUF HOTEL BV",
    "BOTTON AND GARDINER",
    "COMERCIAL WENDY´S CHILE LIMITADA",
    "COLD MIX IND. COM. E REP. LTDA.(BRIZ",
    "CONCESIONARIOS ROGEMENA, S.A.",
    "东莞广泰（家俱）灯饰有限公司",
    "DELOSI S.A.",
    "DEGASA CHILE",
    "FM FURNITURE MARKET",
    "FRANQUICIAS DE CENTROAMERICA S.A. D",
    "FRANQUICIAS PANAMEÑAS",
    "佛山市谷腾家具有限公司",
    "佛山市顺德区龙江镇耀红布艺经营部",
    "FOSHAN BONAI FURNITURE CO.,LTD",
    "GULF & ARAB WORLD RESTAURANT CO WLL",
    "GOLDEN BURGER (MACAU) FOOD COMPANY",
    "H&K INTERNATIONAL",
    "ICR S.A. DE C.V.",
    "IENG LEONG COMPANY LIMITED",
    "佛山市健行家具有限公司",
    "KENTUCKY FOOD GROUP LTD",
    "KUWAIT FOOD CO. (AMERICANA)",
    "KENTUCKY FRIED CHICKEN (BARBADOS) L",
    "KOUT FOOD GROUP",
    "KIAN EGYPT",
    "LA SOCIETE MAROCAINE DE PROJETS TOU",
    "MBG COMERCIALIZADORA SA DE CV",
    "MDS FOODS (PVT) LTD.",
    "MASCO FOODS LTD",
    "NAREX S.A",
    "NESMA UNITED CO",
    "OM MAHALAXMII FOODS PTY LTD",
    "OG FOODS PTY LTD",
    "QSR SUPPLIES & SERVICES INC.",
    "ROCK STONE INTERNATIONAL TRADING FZ",
    "R&R RESTAURANT GROUP LTD",
    "RESTO-GROUP",
    "瑞斯特皮革行",
    "R & G IMPORTS PTY LTD",
    "STERLING CATERING SERVICES",
    "STUART CONSULTANCY LTD",
    "SAS FRIED CHICKEN RUN EXPLOITATION",
    "淘宝",
    "TELE PIZZA S.A.U. SUCURSAL URUGUAY",
    "佛山市禅城区兴之源电子工具经营部",
    "宜家家居有限公司",
    "CASH SALES",
    "浙江德清博格曼建材有限公司",
    "广州意树居艺术品有限公司",
    "寧波精通電子元件有限公司"
]

# 创建 Excel 文件
output_file = os.path.join(os.path.dirname(__file__), "missing_contacts_companies.xlsx")
workbook = openpyxl.Workbook()
worksheet = workbook.active
worksheet.title = "缺少联系人的公司"

# 设置表头样式
top_border = Side(style='thin', color='000000')
bottom_border = Side(style='thin', color='000000')
left_border = Side(style='thin', color='000000')
right_border = Side(style='thin', color='000000')
border = Border(top=top_border, bottom=bottom_border, left=left_border, right=right_border)

header_fill = PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')
header_font = Font(color='FFFFFF', bold=True)
header_alignment = Alignment(horizontal='center', vertical='center')

# 写入表头
headers = ["公司名称", "联系人姓名", "职位", "邮箱", "手机", "工作电话", "备注"]
for col, header in enumerate(headers, 1):
    cell = worksheet.cell(row=1, column=col)
    cell.value = header
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = header_alignment
    cell.border = border

# 设置列宽
worksheet.column_dimensions['A'].width = 40
worksheet.column_dimensions['B'].width = 20
worksheet.column_dimensions['C'].width = 15
worksheet.column_dimensions['D'].width = 30
worksheet.column_dimensions['E'].width = 15
worksheet.column_dimensions['F'].width = 15
worksheet.column_dimensions['G'].width = 30

# 写入公司数据
for row, company in enumerate(missing_contacts_companies, 2):
    cell = worksheet.cell(row=row, column=1)
    cell.value = company
    cell.border = border

workbook.save(output_file)

print(f"Excel 文件已生成: {output_file}")
