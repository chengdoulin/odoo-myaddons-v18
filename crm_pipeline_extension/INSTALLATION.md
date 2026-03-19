# CRM Pipeline Extension - 安装说明

## 系统要求

- Odoo 18.0
- 已安装并启用crm模块
- Python 3.10+
- PostgreSQL 12+

---

## 安装步骤

### 方法1：通过Odoo界面安装（推荐）

#### 步骤1：复制模块文件
将整个`crm_pipeline_extension`文件夹复制到Odoo的addons目录：

**Linux/Mac:**
```bash
cp -r crm_pipeline_extension /path/to/odoo/addons/
# 或
cp -r crm_pipeline_extension /path/to/custom/addons/
```

**Windows:**
```cmd
xcopy crm_pipeline_extension C:\odoo\addons\crm_pipeline_extension\ /E /I
```

#### 步骤2：设置文件权限（仅Linux/Mac）
```bash
sudo chown -R odoo:odoo /path/to/odoo/addons/crm_pipeline_extension
sudo chmod -R 755 /path/to/odoo/addons/crm_pipeline_extension
```

#### 步骤3：重启Odoo服务
**Linux (systemd):**
```bash
sudo systemctl restart odoo
```

**Linux (service):**
```bash
sudo service odoo restart
```

**手动启动:**
```bash
./odoo-bin -c /path/to/odoo.conf
```

**Windows:**
```cmd
net stop odoo
net start odoo
```

#### 步骤4：更新应用列表
1. 登录Odoo
2. 进入"应用"菜单
3. 点击右上角的"更新应用列表"
4. 在弹出的对话框中点击"更新"

#### 步骤5：安装模块
1. 在应用列表中搜索"CRM Pipeline Extension"
2. 点击"安装"按钮
3. 等待安装完成

---

### 方法2：通过命令行安装

#### 使用odoo-bin命令
```bash
./odoo-bin -d your_database -i crm_pipeline_extension --stop-after-init
```

参数说明：
- `-d your_database`: 指定数据库名称
- `-i crm_pipeline_extension`: 安装模块
- `--stop-after-init`: 安装完成后停止

#### 使用odoo-bin升级
如果模块已安装，需要升级：
```bash
./odoo-bin -d your_database -u crm_pipeline_extension --stop-after-init
```

---

### 方法3：通过Docker安装

#### 步骤1：将模块添加到Docker容器

**docker-compose.yml示例:**
```yaml
version: '3'
services:
  odoo:
    image: odoo:18.0
    volumes:
      - ./addons:/mnt/extra-addons
      - ./crm_pipeline_extension:/mnt/extra-addons/crm_pipeline_extension
    environment:
      - HOST=db
      - USER=odoo
      - PASSWORD=odoo
```

#### 步骤2：重启容器
```bash
docker-compose restart odoo
```

#### 步骤3：安装模块
按照方法1的步骤4-5进行

---

## 安装验证

### 1. 检查模块是否已安装
进入：设置 → 技术 → 已安装的模块
搜索："CRM Pipeline Extension"
状态应该显示为"已安装"

### 2. 检查阶段是否创建
进入：CRM → 配置 → Stages
应该能看到：
- Lost
- DueDate (Overdue)

### 3. 检查丢单原因是否创建
进入：CRM → 配置 → Lost Reasons
应该能看到6个默认原因

### 4. 检查字段是否添加
1. 进入CRM → Pipeline
2. 创建或打开一个商机
3. 应该能看到"Due Date"字段（必填）

### 5. 检查定时任务是否创建
进入：设置 → 技术 → 自动化 → 计划任务
搜索："CRM: Check Overdue Leads"
状态应该为"激活"

---

## 安装后配置

### 1. 为现有商机设置Due Date

#### 方法A：使用Odoo Shell（推荐）
```bash
./odoo-bin shell -d your_database
```

然后执行：
```python
from datetime import timedelta
from odoo import fields

# 获取所有没有due_date的商机
leads = env['crm.lead'].search([('due_date', '=', False)])

for lead in leads:
    if lead.date_deadline:
        # 如果有Expected Closing，使用它
        lead.due_date = lead.date_deadline
    else:
        # 否则设置为30天后
        lead.due_date = fields.Date.today() + timedelta(days=30)

env.cr.commit()
print(f"Updated {len(leads)} leads")
```

#### 方法B：批量导入
1. 导出所有商机（CRM → Pipeline → 导出）
2. 在Excel中添加due_date列
3. 填写日期（格式：YYYY-MM-DD）
4. 重新导入

### 2. 配置定时任务频率（可选）
进入：设置 → 技术 → 自动化 → 计划任务
找到："CRM: Check Overdue Leads"
可以修改：
- 执行间隔：默认1天
- 执行时间：默认自动

### 3. 自定义丢单原因（可选）
进入：CRM → 配置 → Lost Reasons
可以：
- 添加新原因
- 编辑现有原因
- 停用不需要的原因

### 4. 调整阶段顺序（可选）
进入：CRM → 配置 → Stages
可以拖动调整阶段顺序

---

## 权限配置

### 默认权限
- **Sales Salesman** (sales_team.group_sale_salesman): 可以查看、创建、修改商机
- **Sales Manager** (sales_team.group_sale_manager): 拥有完全权限

### 自定义权限（如需要）
进入：设置 → 用户和公司 → 组
编辑CRM相关组的权限

---

## 卸载说明

### 注意事项
⚠️ 卸载前请备份数据库！

卸载模块会：
- 删除Due Date相关字段
- 删除Lost和DueDate阶段（如果没有商机使用）
- 删除定时任务

### 卸载步骤

#### 方法1：通过界面卸载
1. 进入"应用"菜单
2. 搜索"CRM Pipeline Extension"
3. 点击"卸载"按钮
4. 确认卸载

#### 方法2：通过命令行卸载
```bash
./odoo-bin -d your_database -u crm_pipeline_extension --stop-after-init
```

---

## 故障排除

### 问题1：模块未出现在应用列表中

**可能原因：**
- 文件未正确复制
- addons路径配置错误
- 未更新应用列表

**解决方案：**
1. 检查文件是否在正确的addons目录
2. 检查odoo.conf中的addons_path配置
3. 重启Odoo服务
4. 更新应用列表

### 问题2：安装失败

**可能原因：**
- 依赖模块未安装
- 数据库权限问题
- XML文件格式错误

**解决方案：**
1. 确保crm模块已安装
2. 检查Odoo日志：`tail -f /var/log/odoo/odoo.log`
3. 检查数据库连接和权限

### 问题3：Due Date字段未显示

**可能原因：**
- 视图缓存问题
- 视图继承失败

**解决方案：**
1. 清除浏览器缓存（Ctrl+Shift+R）
2. 重启Odoo服务
3. 检查视图继承是否正确：设置 → 技术 → 用户界面 → 视图

### 问题4：定时任务未执行

**可能原因：**
- 定时任务未启用
- Odoo cron worker未运行

**解决方案：**
1. 检查定时任务状态：设置 → 技术 → 自动化 → 计划任务
2. 确保Odoo以多进程模式运行（workers > 0）
3. 手动执行测试：
   ```python
   env['crm.lead']._cron_check_overdue_leads()
   ```

### 问题5：Lost按钮不弹出对话框

**可能原因：**
- JavaScript错误
- 向导视图未加载

**解决方案：**
1. 打开浏览器控制台检查错误
2. 清除浏览器缓存
3. 检查wizard视图是否正确加载

---

## 升级说明

### 从旧版本升级

如果将来有新版本，升级步骤：

1. **备份数据库**
   ```bash
   pg_dump your_database > backup.sql
   ```

2. **替换模块文件**
   ```bash
   cp -r crm_pipeline_extension_new /path/to/odoo/addons/crm_pipeline_extension
   ```

3. **重启Odoo**
   ```bash
   sudo systemctl restart odoo
   ```

4. **升级模块**
   ```bash
   ./odoo-bin -d your_database -u crm_pipeline_extension --stop-after-init
   ```

---

## 技术支持

### 日志位置
- **Linux**: `/var/log/odoo/odoo.log`
- **Windows**: `C:\Program Files\Odoo\server\odoo.log`

### 调试模式
启动Odoo时添加`--log-level=debug`参数：
```bash
./odoo-bin -c odoo.conf --log-level=debug
```

### 获取帮助
如遇到问题：
1. 查看日志文件
2. 检查DEPLOYMENT_CHECKLIST.md
3. 查看常见问题（使用指南.md）
4. 联系技术支持

---

## 检查清单

安装完成后，请确认：

- [ ] 模块已成功安装
- [ ] Lost阶段已创建
- [ ] DueDate阶段已创建
- [ ] 6个默认丢单原因已创建
- [ ] Due Date字段在表单中显示
- [ ] Due Date字段为必填
- [ ] 卡片视图显示日期信息
- [ ] 筛选器"已过期"可用
- [ ] 筛选器"即将过期"可用
- [ ] 定时任务已创建并激活
- [ ] 现有商机已设置Due Date
- [ ] Lost按钮弹出原因对话框
- [ ] 测试创建新商机
- [ ] 测试修改Due Date
- [ ] 测试标记Lost
- [ ] 测试过期检测

---

**版本：** 18.0.1.0.0  
**最后更新：** 2024  
**支持：** https://www.yourcompany.com
