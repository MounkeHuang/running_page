# 运动数据导出系统架构

## 系统架构图

```mermaid
graph TB
    subgraph "用户层"
        A[用户] --> B[Web界面/CLI工具]
    end
    
    subgraph "应用接口层"
        B --> C{选择应用}
        C --> D[咕咚 Codoon]
        C --> E[Keep]
        C --> F[Strava]
        C --> G[悦跑圈]
        C --> H[其他应用]
    end
    
    subgraph "认证模块"
        D --> I[OAuth2.0/登录认证]
        E --> I
        F --> I
        G --> I
        H --> I
        I --> J[Token管理]
    end
    
    subgraph "数据获取层"
        J --> K[API请求模块]
        K --> L[数据解析器]
        L --> M[数据过滤器]
        M --> N{数据类型}
        N --> O[跑步数据]
        N --> P[骑行数据]
        N --> Q[其他运动]
    end
    
    subgraph "数据处理层"
        O --> R[数据标准化]
        P --> R
        Q --> R
        R --> S[格式转换]
        S --> T[GPX/TCX/FIT/JSON]
    end
    
    subgraph "存储输出层"
        T --> U[本地文件保存]
        T --> V[云存储]
        T --> W[数据库]
        U --> X[导出完成]
    end
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style I fill:#ffebee
    style K fill:#e8f5e9
    style R fill:#fff8e1
    style T fill:#fce4ec
    style X fill:#c8e6c9
```

## 数据流转流程图

```mermaid
sequenceDiagram
    participant User as 用户
    participant App as 导出工具
    participant API as 运动应用API
    participant DB as 本地存储
    
    User->>App: 选择应用(咕咚/Keep等)
    App->>User: 请求登录认证
    User->>App: 输入账号密码/OAuth授权
    App->>API: 获取Access Token
    API-->>App: 返回Token
    App->>User: 选择运动类型(跑步/骑行)
    User->>App: 确认选择
    App->>API: 请求运动数据列表
    API-->>App: 返回数据列表
    App->>User: 显示可导出数据
    User->>App: 选择具体记录
    loop 每条记录
        App->>API: 获取详细数据
        API-->>App: 返回原始数据
        App->>App: 数据解析与标准化
        App->>App: 格式转换(GPX/TCX等)
        App->>DB: 保存文件
    end
    App->>User: 导出完成通知
```

## 核心模块设计

### 1. 认证模块 (Authentication Module)
- **功能**: 处理不同应用的登录方式
- **支持方式**:
  - OAuth 2.0 (Strava, Keep)
  - 账号密码登录 (咕咚)
  - Cookie/Session保持
- **Token管理**: 自动刷新、过期检测

### 2. 数据获取模块 (Data Fetcher)
- **API适配器**: 针对不同应用的API接口
- **分页处理**: 大数据量分批获取
- **重试机制**: 网络异常自动重试
- **速率限制**: 避免触发API限流

### 3. 数据解析模块 (Data Parser)
- **原始数据解析**: JSON/XML解析
- **字段映射**: 统一不同应用的数据结构
- **数据清洗**: 去除无效数据、修复错误

### 4. 格式转换模块 (Format Converter)
- **支持格式**:
  - GPX (GPS Exchange Format)
  - TCX (Training Center XML)
  - FIT (Flexible and Interoperable Data Transfer)
  - JSON (原始数据备份)
  - CSV (表格数据)

### 5. 存储模块 (Storage)
- **本地存储**: 按日期/类型分类保存
- **元数据管理**: 记录导出时间、来源等
- **增量导出**: 只导出新增数据
