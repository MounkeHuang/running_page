# 咕咚运动数据导出工具使用说明

## 功能特性

✅ **支持多种运动类型**：跑步、骑行、徒步等
✅ **时间段筛选**：可按起止日期导出数据
✅ **多种输出格式**：JSON、GPX、TCX
✅ **装备信息**：自动包含装备数据（如有）
✅ **默认导出全部**：无需额外参数即可导出所有历史数据

## 快速开始

### 1. 导出所有跑步数据（JSON + GPX + TCX）

```bash
cd /workspace
python run_page/codoon_sync.py <手机号> <密码> --export-only
```

### 2. 仅导出骑行数据

```bash
python run_page/codoon_sync.py <手机号> <密码> --export-only --sports-type 2
```

### 3. 导出指定时间段的数据

```bash
# 导出 2023 年的所有运动数据
python run_page/codoon_sync.py <手机号> <密码> --export-only \
    --start-date 2023-01-01 --end-date 2023-12-31
```

### 4. 使用 refresh_token 导出（推荐）

首次登录后会显示 refresh_token 和 user_id，后续可直接使用：

```bash
python run_page/codoon_sync.py <refresh_token> <user_id> \
    --from-auth-token --export-only
```

## 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `mobile_or_token` | 手机号/邮箱或 refresh_token | `13800138000` |
| `password_or_user_id` | 密码或 user_id | `your_password` |
| `--export-only` | 仅导出数据，不同步到数据库 | 必选（用于导出） |
| `--sports-type` | 运动类型：0=徒步，1=跑步，2=骑行 | `--sports-type 2` |
| `--start-date` | 开始日期（YYYY-MM-DD） | `--start-date 2023-01-01` |
| `--end-date` | 结束日期（YYYY-MM-DD） | `--end-date 2023-12-31` |
| `--from-auth-token` | 使用 refresh_token 模式 | 配合 token 使用 |
| `--with-gpx` | 同时导出 GPX 格式 | 默认已包含 |
| `--with-tcx` | 同时导出 TCX 格式 | 默认已包含 |

## 输出目录结构

导出数据保存在 `./codoon_exports/` 目录下：

```
codoon_exports/
├── running/           # 跑步数据
│   ├── 12345.json     # 详细数据（含轨迹、心率、装备等）
│   ├── 12345.gpx      # GPX 格式轨迹
│   ├── 12345.tcx      # TCX 格式训练数据
│   └── summary.json   # 汇总信息
├── cycling/           # 骑行数据
│   └── ...
└── all/               # 全部运动类型
    └── ...
```

## 数据字段说明

每个 JSON 文件包含以下关键信息：

- `id`: 运动记录 ID
- `start_time`: 开始时间
- `end_time`: 结束时间
- `total_length`: 总距离（米）
- `total_time`: 总时长（秒）
- `total_calories`: 消耗卡路里
- `points`: 轨迹点（经纬度、海拔、时间）
- `heart_rate`: 心率数据
- `equipment`: 装备信息（如有）
- `sports_type`: 运动类型

## 常用场景示例

### 场景 1：备份所有历史数据
```bash
python run_page/codoon_sync.py 13800138000 mypassword --export-only
```

### 场景 2：只导出 2024 年的骑行数据
```bash
python run_page/codoon_sync.py 13800138000 mypassword \
    --export-only --sports-type 2 \
    --start-date 2024-01-01 --end-date 2024-12-31
```

### 场景 3：获取 token 后批量导出
```bash
# 首次登录（会显示 token）
python run_page/codoon_sync.py 13800138000 mypassword

# 使用 token 导出（更安全）
python run_page/codoon_sync.py YOUR_REFRESH_TOKEN YOUR_USER_ID \
    --from-auth-token --export-only
```

### 场景 4：导出特定类型并生成 GPX
```bash
python run_page/codoon_sync.py 13800138000 mypassword \
    --export-only --sports-type 1 --with-gpx
```

## 注意事项

1. **IS_ONLY_RUN 设置**：代码中已将 `IS_ONLY_RUN` 设为 `False`，支持所有运动类型
2. **数据隐私**：导出的数据包含个人轨迹信息，请妥善保管
3. **API 限制**：建议分批导出大量数据，避免触发 API 限流
4. **首次使用**：建议先用小时间段测试，确认正常后再全量导出

## 故障排查

**问题**: `'Codoon' object has no attribute 'base_url'`
**解决**: 已修复，`base_url` 现在是模块级变量

**问题**: 登录后提示 `refresh_token expired`
**解决**: 重新使用账号密码登录获取新 token

**问题**: 未找到运动记录
**解决**: 
- 检查 `IS_ONLY_RUN` 设置（已默认为 False）
- 检查 `--sports-type` 参数是否正确
- 确认账号确实有对应类型的运动数据

## 技术实现

- 基于项目中已有的 `codoon_sync.py` 扩展
- 集成咕咚官方 API 签名算法
- 支持增量导出和全量导出
- 自动处理坐标转换（如需要）
