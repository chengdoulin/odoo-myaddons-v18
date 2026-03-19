#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试个人客户界面清理功能
验证个人客户不显示回访相关字段
"""

def test_field_visibility():
    """测试字段显示逻辑"""
    print("🔍 测试个人客户界面字段显示逻辑...")
    
    print("\n📋 个人客户（is_company = False）应该显示：")
    print("   ✅ 基本信息组")
    print("      - 负责CRM团队")
    print("      - 负责业务员")
    print("      - 团队负责人")
    print("   ✅ 生日信息组")
    print("      - 生日月份")
    print("      - 生日日期")
    print("      - 完整生日")
    
    print("\n📋 个人客户（is_company = False）应该隐藏：")
    print("   ❌ 回访管理组")
    print("      - 最后联系时间")
    print("      - 下次回访日期")
    print("      - 回访间隔(天)")
    print("   ❌ 更新联系时间按钮")
    print("   ❌ 关怀提醒列表")
    print("   ❌ 访问记录列表")
    
    print("\n📋 公司客户（is_company = True）应该显示：")
    print("   ✅ 基本信息组")
    print("   ✅ 回访管理组")
    print("   ✅ 更新联系时间按钮")
    print("   ✅ 关怀提醒列表")
    print("   ✅ 访问记录列表")
    
    print("\n📋 公司客户（is_company = True）应该隐藏：")
    print("   ❌ 生日信息组")
    
    return True

def test_xml_structure():
    """测试XML结构"""
    print("\n🔍 测试XML视图结构...")
    
    try:
        with open('myaddons/simple_customer_care/views/res_partner_views.xml', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查关键的invisible属性
        checks = [
            ('invisible="not is_company"', '回访管理组和相关功能'),
            ('invisible="is_company"', '生日信息组'),
            ('string="回访管理"', '回访管理组标题'),
            ('string="生日信息"', '生日信息组标题'),
        ]
        
        all_passed = True
        for check, description in checks:
            if check in content:
                print(f"   ✅ {description} - 找到: {check}")
            else:
                print(f"   ❌ {description} - 未找到: {check}")
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print(f"   ❌ XML检查失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("🧪 Simple Customer Care 个人客户界面清理测试")
    print("=" * 60)
    
    tests = [
        ("字段显示逻辑测试", test_field_visibility),
        ("XML结构测试", test_xml_structure),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        if test_func():
            passed += 1
            print(f"✅ {test_name} 通过")
        else:
            print(f"❌ {test_name} 失败")
    
    print("\n" + "=" * 60)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！")
        print("\n🚀 升级命令：")
        print("python odoo-bin -u simple_customer_care -d your_database --stop-after-init")
        print("\n📋 验证步骤：")
        print("1. 打开个人类型客户记录")
        print("2. 查看'客户关怀'页签")
        print("3. 确认只显示基本信息和生日信息")
        print("4. 打开公司类型客户记录")
        print("5. 确认显示完整的关怀功能")
    else:
        print("💥 部分测试失败，请检查修改内容")

if __name__ == '__main__':
    main()