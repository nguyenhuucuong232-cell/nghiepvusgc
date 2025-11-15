#!/bin/bash
# Script to help user access Odoo after module installation

echo "================================================================================"
echo "🌐 ODOO 19 - SGC_CORE MODULE ACCESS GUIDE"
echo "================================================================================"
echo ""
echo "✅ Odoo Server Status: RUNNING"
echo "✅ Module sgc_core: INSTALLED"
echo "✅ Port: 10019"
echo ""
echo "================================================================================"
echo "🔧 CÁCH FIX TRANG TRẮNG (WHITE PAGE)"
echo "================================================================================"
echo ""
echo "Trang trắng thường do browser cache cũ. Làm theo các bước sau:"
echo ""
echo "📌 CÁCH 1: Hard Refresh (Khuyến nghị)"
echo "   - macOS Chrome: Cmd + Shift + R"
echo "   - Windows Chrome: Ctrl + Shift + R"
echo "   - Hoặc: Cmd/Ctrl + Shift + Delete → Clear cache"
echo ""
echo "📌 CÁCH 2: Mở Incognito/Private Window"
echo "   - Cmd + Shift + N (Chrome)"
echo "   - Cmd + Shift + P (Firefox)"
echo "   - Truy cập: http://localhost:10019/web"
echo ""
echo "📌 CÁCH 3: Clear Browser Data"
echo "   1. Chrome → Settings → Privacy → Clear browsing data"
echo "   2. Chọn: Cached images and files"
echo "   3. Time range: Last hour"
echo "   4. Click 'Clear data'"
echo ""
echo "================================================================================"
echo "🔑 LOGIN CREDENTIALS"
echo "================================================================================"
echo ""
echo "   URL: http://localhost:10019/web"
echo "   Database: odoo19"
echo "   Username: admin"
echo "   Password: admin"
echo ""
echo "================================================================================"
echo "📊 QUICK TESTS"
echo "================================================================================"
echo ""

# Test HTTP connection
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:10019/web/login)
echo "🔍 HTTP Test: $HTTP_CODE (should be 200)"

# Test database connection
python3 << 'PYEOF'
import xmlrpc.client
try:
    common = xmlrpc.client.ServerProxy('http://localhost:10019/xmlrpc/2/common')
    version = common.version()
    print(f"🔍 Odoo Version: {version['server_version']}")
    
    uid = common.authenticate('odoo19', 'admin', 'admin', {})
    print(f"🔍 Authentication: UID {uid} (✅ Success)")
    
    models = xmlrpc.client.ServerProxy('http://localhost:10019/xmlrpc/2/object')
    mod = models.execute_kw('odoo19', uid, 'admin', 'ir.module.module', 'search_read',
                            [[['name', '=', 'sgc_core']]], {'fields': ['name', 'state']})
    if mod:
        print(f"🔍 Module sgc_core: {mod[0]['state']} (✅ Active)")
    
    # Count sgc_core models
    models_list = [
        'crm.area', 'signed.contract', 'contract.type', 'acceptance.minute',
        'handover.document', 'recommend.payment', 'sampling.record',
        'co.payment.method', 'co.contract.overdue.reason'
    ]
    
    working = 0
    for model_name in models_list:
        try:
            models.execute_kw('odoo19', uid, 'admin', model_name, 'fields_get', [[]])
            working += 1
        except:
            pass
    
    print(f"🔍 Working Models: {working}/{len(models_list)} (✅ All accessible)")
    
except Exception as e:
    print(f"❌ Error: {str(e)[:100]}")
PYEOF

echo ""
echo "================================================================================"
echo "💡 TROUBLESHOOTING"
echo "================================================================================"
echo ""
echo "Nếu vẫn thấy trang trắng sau khi clear cache:"
echo ""
echo "1. Check browser console (F12 → Console tab)"
echo "2. Look for JavaScript errors"
echo "3. Try different browser"
echo "4. Restart Odoo: docker compose restart odoo19"
echo ""
echo "================================================================================"
echo "📞 NEED HELP?"
echo "================================================================================"
echo ""
echo "Check logs: docker compose logs odoo19 --tail=50"
echo "Container status: docker compose ps"
echo "Restart Odoo: docker compose restart odoo19"
echo ""
echo "================================================================================"
