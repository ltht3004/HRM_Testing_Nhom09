import codecs
import re

att_file = r'd:\Hoc tap\NAM 3 KI 2\kiemthu\cuoiky\HRM_Testing_Nhom09\pages\templates\report_attendance.html'
try:
    with codecs.open(att_file, 'r', 'utf-8') as f:
        att_html = f.read()

    # 1. Update UI colors for pie legend
    att_html = att_html.replace('bg-[#6b5344]', 'bg-[#4f46e5]')
    att_html = att_html.replace('bg-[#d25b57]', 'bg-[#10b981]')

    # 2. Add shadeColor function if missing
    if "function shadeColor" not in att_html:
        shade_func = """
        function shadeColor(color, percent) {
            let R = parseInt(color.substring(1, 3), 16);
            let G = parseInt(color.substring(3, 5), 16);
            let B = parseInt(color.substring(5, 7), 16);
            R = parseInt(R * (100 + percent) / 100);
            G = parseInt(G * (100 + percent) / 100);
            B = parseInt(B * (100 + percent) / 100);
            R = (R < 255) ? R : 255; G = (G < 255) ? G : 255; B = (B < 255) ? B : 255;
            const RR = ((R.toString(16).length == 1) ? "0" + R.toString(16) : R.toString(16));
            const GG = ((G.toString(16).length == 1) ? "0" + G.toString(16) : G.toString(16));
            const BB = ((B.toString(16).length == 1) ? "0" + B.toString(16) : B.toString(16));
            return "#" + RR + GG + BB;
        }
        """
        att_html = att_html.replace('</script>', shade_func + '\n    </script>')

    # 3. Replace drawAttendanceBarChart with animated gradient version
    bar_anim = """
        function drawAttendanceBarChart() {
            const canvas = document.getElementById('attendanceBarChart');
            if (!canvas) return;
            const ctx = canvas.getContext('2d');
            const dpr = window.devicePixelRatio || 1;
            canvas.width = 640 * dpr;
            canvas.height = 280 * dpr;
            ctx.scale(dpr, dpr);

            const posData = {};
            mockData.forEach(r => {
                posData[r.chucvu] = (posData[r.chucvu] || 0) + parseFloat(r.tongGio || 0);
            });
            const data = Object.keys(posData).map(pos => ({ label: pos, hours: posData[pos] }));
            if (data.length === 0) return;

            const padding = { top: 36, right: 20, bottom: 64, left: 20 };
            const chartWidth = 640 - padding.left - padding.right;
            const chartHeight = 280 - padding.top - padding.bottom;
            const maxHours = Math.max(...data.map(d => d.hours)) * 1.2 || 100;
            const colWidth = chartWidth / data.length;
            const barWidth = Math.min(80, colWidth * 0.5);
            const colors = ['#4f46e5', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444'];

            let startTime = null;
            function animate(timestamp) {
                if (!startTime) startTime = timestamp;
                const progress = Math.min((timestamp - startTime) / 1000, 1);
                const eased = 1 - Math.pow(1 - progress, 3);
                ctx.clearRect(0, 0, 640, 280);

                // draw base line
                ctx.strokeStyle = '#d9d5d1';
                ctx.lineWidth = 1;
                ctx.beginPath();
                ctx.moveTo(padding.left, padding.top + chartHeight);
                ctx.lineTo(padding.left + chartWidth, padding.top + chartHeight);
                ctx.stroke();

                data.forEach((item, index) => {
                    const x = padding.left + index * colWidth + (colWidth - barWidth) / 2;
                    const h = (item.hours / maxHours) * chartHeight * eased;
                    const y = padding.top + chartHeight - h;

                    const grad = ctx.createLinearGradient(x, y, x, y + h);
                    const color = colors[index % colors.length];
                    grad.addColorStop(0, color);
                    grad.addColorStop(1, shadeColor(color, -20));

                    ctx.fillStyle = grad;
                    ctx.beginPath();
                    if (ctx.roundRect) ctx.roundRect(x, y, barWidth, h, [8, 8, 0, 0]); else ctx.rect(x, y, barWidth, h);
                    ctx.fill();

                    // Label & Value
                    ctx.fillStyle = '#4B2E1F';
                    ctx.font = 'bold 14px Montserrat, sans-serif';
                    ctx.textAlign = 'center';
                    ctx.fillText(item.hours + 'h', x + barWidth / 2, y - 10);
                    ctx.fillStyle = '#6b7280';
                    ctx.font = '500 13px Montserrat, sans-serif';
                    ctx.fillText(item.label, x + barWidth / 2, padding.top + chartHeight + 20);
                });
                if (progress < 1) requestAnimationFrame(animate);
            }
            requestAnimationFrame(animate);
        }
    """
    
    # regex replace drawAttendanceBarChart
    att_html = re.sub(r'function drawAttendanceBarChart\(\)\s*\{.*?\}\n\s*(?=// Draw attendance donut chart)', bar_anim + '\n        ', att_html, flags=re.DOTALL)

    # 4. Replace drawAttendanceDonutChart with animated ring version
    donut_anim = """
        function drawAttendanceDonutChart() {
            const canvas = document.getElementById('attendanceDonutChart');
            if (!canvas) return;
            const dpr = window.devicePixelRatio || 1;
            canvas.width = 220 * dpr;
            canvas.height = 220 * dpr;
            const ctx = canvas.getContext('2d');
            ctx.scale(dpr, dpr);

            let totalNghi = 0, totalKhong = 0;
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
                { percentage: (totalNghi/sum)*100, color: '#4f46e5' },
                { percentage: (totalKhong/sum)*100, color: '#10b981' }
            ];

            let startTime = null;
            function animate(timestamp) {
                if (!startTime) startTime = timestamp;
                const progress = Math.min((timestamp - startTime) / 1000, 1);
                const eased = progress < 0.5 ? 2 * progress * progress : 1 - Math.pow(-2 * progress + 2, 2) / 2;

                ctx.clearRect(0, 0, 220, 220);
                const centerX = 110, centerY = 110, radius = 90, innerRadius = 65;
                let startAngle = -Math.PI / 2;

                data.forEach(item => {
                    const sliceAngle = (item.percentage / 100) * Math.PI * 2 * eased;
                    if (sliceAngle <= 0) return;
                    ctx.beginPath();
                    ctx.arc(centerX, centerY, radius, startAngle, startAngle + sliceAngle);
                    ctx.lineTo(centerX + Math.cos(startAngle + sliceAngle) * innerRadius, centerY + Math.sin(startAngle + sliceAngle) * innerRadius);
                    ctx.arc(centerX, centerY, innerRadius, startAngle + sliceAngle, startAngle, true);
                    ctx.closePath();
                    ctx.fillStyle = item.color;
                    ctx.fill();
                    startAngle += sliceAngle;
                });
                if (progress < 1) requestAnimationFrame(animate);
            }
            requestAnimationFrame(animate);
        }
    """
    
    # regex replace drawAttendanceDonutChart
    att_html = re.sub(r'function drawAttendanceDonutChart\(\)\s*\{.*?\}\n\s*(?=window\.addEventListener\()', donut_anim + '\n        ', att_html, flags=re.DOTALL)

    with codecs.open(att_file, 'w', 'utf-8') as f:
        f.write(att_html)
    print("Done")
except Exception as e:
    print("Error:", e)
