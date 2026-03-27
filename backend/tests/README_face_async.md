# 人脸识别异步优化方案说明

## 问题背景

原有的人脸识别采用同步处理方式，使用 CNN 模型时处理时间过长（10-30秒），导致小程序请求超时。而使用 HOG 模型虽然速度快，但准确率不足，无法识别同一个人。

## 解决方案

采用**异步处理 + 图片预处理**的组合方案：

### 1. 异步任务处理

**架构设计：**
- 提交人脸照片后立即返回任务 ID
- 后台线程异步处理人脸识别
- 前端轮询查询任务状态和结果

**优点：**
- 彻底解决超时问题
- 保持 CNN 模型的高准确率
- 用户体验良好（显示进度）

**技术实现：**
- 新增 `FaceRecognitionTask` 模型记录任务状态
- 使用 Python threading 实现后台处理
- 提供轮询接口查询任务进度

### 2. 图片预处理优化

**优化策略：**
- 将大图片缩放到 800px
- 减少 30-50% 的处理时间
- 保持人脸识别准确率

**技术实现：**
- 使用 Pillow 进行图片缩放
- 采用高质量算法（LANCZOS）
- 自动清理临时文件

## 数据库变更

新增表：`face_recognition_tasks`

```sql
CREATE TABLE face_recognition_tasks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    task_id CHAR(36) UNIQUE NOT NULL,
    task_type VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL,
    face_image VARCHAR(255) NOT NULL,
    user_id INT NULL,
    result_data JSON NULL,
    error_message TEXT NULL,
    created_at DATETIME NOT NULL,
    started_at DATETIME NULL,
    completed_at DATETIME NULL,
    INDEX idx_task_id (task_id),
    INDEX idx_status_created (status, created_at)
);
```

## API 接口变更

### 原接口（同步）

```
POST /api/face-auth/login/
请求: { "face_image": "/media/uploads/xxx.jpg" }
响应: { "code": 0, "data": { "token": "...", "user": {...} } }
```

### 新接口（异步）

**1. 提交任务**
```
POST /api/face-auth/login/
请求: { "face_image": "/media/uploads/xxx.jpg" }
响应: { 
  "code": 0, 
  "data": { 
    "task_id": "uuid", 
    "status": "pending" 
  } 
}
```

**2. 查询状态**
```
GET /api/face-auth/login/status/{task_id}/
响应: { 
  "code": 0, 
  "data": { 
    "task_id": "uuid",
    "status": "success|failed|processing|pending",
    "result": { "token": "...", "user": {...} },  // 成功时
    "error": "错误信息"  // 失败时
  } 
}
```

## 小程序端实现

### 轮询逻辑

```javascript
async handleFaceLogin() {
  // 1. 上传图片
  const uploadRes = await uploadImage(tempFilePath)
  
  // 2. 提交任务
  const loginRes = await faceApi.login(uploadRes.url)
  const taskId = loginRes.data.task_id
  
  // 3. 轮询查询
  await pollTaskStatus(taskId)
}

async pollTaskStatus(taskId) {
  const maxAttempts = 30  // 最多 30 次
  const interval = 2000   // 每 2 秒
  
  for (let i = 0; i < maxAttempts; i++) {
    const res = await faceApi.getLoginTaskStatus(taskId)
    
    if (res.data.status === 'success') {
      // 登录成功
      handleLoginSuccess(res.data.result)
      return
    } else if (res.data.status === 'failed') {
      // 识别失败
      throw new Error(res.data.error)
    }
    
    // 继续等待
    await sleep(interval)
  }
  
  throw new Error('识别超时')
}
```

## 性能对比

| 方案 | 处理时间 | 准确率 | 超时风险 |
|------|---------|--------|---------|
| HOG 同步 | 2-5秒 | 低 ⭐⭐ | 无 |
| CNN 同步 | 10-30秒 | 高 ⭐⭐⭐⭐⭐ | 高 ❌ |
| CNN 异步 + 预处理 | 5-15秒 | 高 ⭐⭐⭐⭐⭐ | 无 ✅ |

## 测试方法

### 1. 性能测试
```bash
cd backend
.\venv\Scripts\python.exe tests/test_face_performance.py
```

### 2. 异步功能测试
```bash
cd backend
.\venv\Scripts\python.exe tests/test_face_async.py
```

### 3. 完整 API 测试
```bash
cd backend
.\venv\Scripts\python.exe tests/test_face_auth_api.py
```

## 答辩要点

### 技术亮点

1. **异步架构设计**
   - 采用任务队列模式
   - 前后端分离的异步通信
   - 状态机管理任务生命周期

2. **性能优化策略**
   - 图片预处理减少计算量
   - CNN 模型保证准确率
   - 轮询机制提供实时反馈

3. **用户体验优化**
   - 不会超时，避免用户等待焦虑
   - 显示处理进度
   - 友好的错误提示

### 可扩展性

1. **支持更多任务类型**
   - 当前：登录、注册
   - 未来：批量识别、人脸比对

2. **支持分布式部署**
   - 任务表可迁移到 Redis
   - 后台处理可改为 Celery
   - 支持多服务器负载均衡

3. **支持实时通知**
   - 可接入 WebSocket
   - 主动推送结果，无需轮询

## 注意事项

1. **线程安全**
   - Django ORM 在线程中使用需注意连接管理
   - 当前使用 daemon 线程，进程退出时自动清理

2. **任务清理**
   - 建议定期清理过期任务（如 24 小时前的）
   - 可通过 Django 管理命令实现

3. **并发控制**
   - 当前无并发限制
   - 生产环境建议限制同时处理的任务数

## 依赖库

```
Django>=4.2
djangorestframework>=3.14.0
face_recognition>=1.3.0
numpy>=1.20.0
Pillow>=8.0.0
```

## 总结

该方案在保证准确率的前提下，通过异步处理和图片优化解决了超时问题，是适合毕业设计的工程化方案。既有技术深度（异步架构、性能优化），又有实用价值（解决实际问题），便于答辩讲解。
