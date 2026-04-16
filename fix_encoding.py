import codecs
import re

salary_file = r'd:\Hoc tap\NAM 3 KI 2\kiemthu\cuoiky\HRM_Testing_Nhom09\pages\templates\report_salary.html'
att_file = r'd:\Hoc tap\NAM 3 KI 2\kiemthu\New folder\HRM_Testing_Nhom09\pages\report\report_attendance.html'
out_file = r'd:\Hoc tap\NAM 3 KI 2\kiemthu\cuoiky\HRM_Testing_Nhom09\pages\templates\report_attendance.html'

with codecs.open(salary_file, 'r', 'utf-8') as f:
    salary_html = f.read()

with codecs.open(att_file, 'r', 'utf-8') as f:
    att_html = f.read()

# 1. Update static tags and images
if "{% load static %}" not in att_html:
    att_html = "{% load static %}\n" + att_html

att_html = att_html.replace('../../assets/images/logo.png', "{% static 'images/logo.png' %}")

# 2. Steal the Navigation from salary
import re
nav_match = re.search(r'<nav.*?</nav>', salary_html, re.DOTALL)
if nav_match:
    nav_block = nav_match.group(0)
    
    # modify active state
    nav_block = nav_block.replace('class="active-report">Báo cáo lương', '>Báo cáo lương')
    nav_block = nav_block.replace('>Báo cáo chấm công', ' class="active-report">Báo cáo chấm công')
    
    # replace in attendance
    att_html = re.sub(r'<nav.*?</nav>', nav_block, att_html, flags=re.DOTALL)

# 3. Add UI IDs for dynamic updates
att_html = att_html.replace(
    '<span class="text-[28px] font-bold text-[#4B2E1F]">50</span>',
    '<span id="donutTotalText" class="text-[28px] font-bold text-[#4B2E1F]">0</span>'
)
att_html = att_html.replace(
    '<div class="text-[13px] text-gray-500">42 (84%)</div>',
    '<div id="phepText" class="text-[13px] text-gray-500">0 (0%)</div>'
)
att_html = att_html.replace(
    '<div class="text-[13px] text-gray-500">8 (16%)</div>',
    '<div id="khongPhepText" class="text-[13px] text-gray-500">0 (0%)</div>'
)

# Replace Javascript logic block for bar chart
old_barchart_js = r"""const data = \[\s*{\s*label:\s*'Pha chế'.*?\s+\];"""
new_barchart_js = """
            const posData = {};
            mockData.forEach(r => {
                posData[r.chucvu] = (posData[r.chucvu] || 0) + parseFloat(r.tongGio || 0);
            });
            const data = Object.keys(posData).map(pos => ({ label: pos, hours: posData[pos] }));
            if (data.length === 0) return;
            const colors = ['#6b5344', '#8b7d78', '#a39a95', '#d4cdc8', '#f3ebe5'];
            data.sort((a,b) => b.hours - a.hours);
            data.forEach((d, i) => d.color = colors[i % colors.length]);
"""
att_html = re.sub(old_barchart_js, new_barchart_js, att_html, flags=re.DOTALL)

# Replace Javascript logic block for donut chart
old_donut_js = r"""const data = \[\s*{ percentage: 84.*?\s+\];"""
new_donut_js = """
            let totalNghi = 0;
            let totalKhong = 0;
            mockData.forEach(r => {
                totalNghi += parseFloat(r.nghiPhep || 0);
                totalKhong += parseFloat(r.khongPhep || 0);
            });
            const sum = totalNghi + totalKhong;
            if (sum === 0) return;
            
            document.getElementById('donutTotalText').innerHTML = sum;
            document.getElementById('phepText').innerHTML = totalNghi + " (" + Math.round((totalNghi/sum)*100) + "%)";
            document.getElementById('khongPhepText').innerHTML = totalKhong + " (" + Math.round((totalKhong/sum)*100) + "%)";

            const data = [
                { percentage: (totalNghi/sum)*100, color: '#6b5344' },
                { percentage: (totalKhong/sum)*100, color: '#d25b57' }
            ];
"""
att_html = re.sub(old_donut_js, new_donut_js, att_html, flags=re.DOTALL)


# Fallback for mockData if empty
fallback_js = """
        const hasFilter = Array.from(new URLSearchParams(window.location.search).values()).some(v => v && v !== 'Tất cả' && v !== 'Chu kỳ làm việc' && v !== 'Tìm kiếm');
        if (mockData.length === 0 && !hasFilter) {
            mockData.push(
                { maNV: 'NV001', ten: 'Nguyễn Văn A', chucvu: 'Pha chế', thang: '04/2026', tongGio: 160, nghiPhep: 2, khongPhep: 0 },
                { maNV: 'NV002', ten: 'Trần Thị B', chucvu: 'Phục vụ', thang: '04/2026', tongGio: 158, nghiPhep: 1, khongPhep: 0 },
                { maNV: 'NV003', ten: 'Lê Văn C', chucvu: 'Quản lý', thang: '04/2026', tongGio: 200, nghiPhep: 0, khongPhep: 0 }
            );
        }
"""

att_html = att_html.replace('];\r\n\r\n        function renderRows()', '];\n' + fallback_js + '\n        function renderRows()')
att_html = att_html.replace('];\n\n        function renderRows()', '];\n' + fallback_js + '\n        function renderRows()')

# Write out correctly
with codecs.open(out_file, 'w', 'utf-8') as f:
    f.write(att_html)

print("Done generating updated attendance file.")
