# 双色球预测系统 - 前端项目

## 📖 项目简介

基于Vue 3 + TypeScript的双色球预测系统前端应用，提供预测、历史数据查询、数据分析等功能。

## ✨ 技术栈

- **框架**: Vue 3.5 (Composition API)
- **构建工具**: Vite 7.2
- **语言**: TypeScript 5.9 (严格模式)
- **UI库**: Ant Design Vue 4.2
- **CSS框架**: Tailwind CSS v4
- **状态管理**: Pinia 2.3
- **路由**: Vue Router 4.6
- **图表**: ECharts 5.6 + vue-echarts 7.0
- **HTTP客户端**: Axios 1.13
- **日期处理**: dayjs 1.11

## 🚀 快速开始

### 环境要求

- Node.js: 20.19+ 或 22.12+
- pnpm: 10.18+

### 安装依赖

```bash
pnpm install
```

### 开发模式

```bash
# 使用启动脚本 (推荐)
../../scripts/start-web.sh

# 或直接使用pnpm命令
pnpm dev
```

开发服务器将在 http://localhost:3000 启动

### 生产构建

```bash
# 使用构建脚本 (推荐)
../../scripts/build-web.sh

# 或直接使用pnpm命令
pnpm build
```

### 代码检查

```bash
# ESLint检查
pnpm lint

# Prettier格式化
pnpm format
```

## 📝 开发规范

### 代码质量标准

1. **单文件行数限制**: ≤300行 (严格遵守)
2. **文件夹文件数限制**: ≤8个文件 (严格遵守)
3. **TypeScript严格模式**: 禁止使用`any`类型
4. **注释规范**: 100%使用中文注释
5. **Tailwind CSS v4**: 禁止使用`@apply`指令

## 🎨 主要功能

### 1. 首页仪表盘 (Dashboard)

- 统计卡片: 总预测次数、今日预测、最新期号、数据更新时间
- 最新开奖: 展示最新一期双色球开奖号码
- 快速预测: 快捷预测表单
- 最近记录: 最近10条预测记录

### 2. 预测功能页 (Predict)

- 策略选择器: 保守、平衡、激进三种策略
- 预测参数: 选择策略、预测组数、期数范围
- 结果展示: 球号展示、置信度、一键复制

### 3. 历史数据页 (History)

- 数据筛选: 按期号、日期范围筛选
- 数据表格: 分页展示历史开奖数据
- 球号高亮: 红球/蓝球渐变展示

### 4. 数据分析页 (Analysis)

- 频率分析: 红球/蓝球出现频率柱状图
- 奇偶分布: 奇偶比例饼图
- 参数调节: 分析30/50/100期数据

## 📊 性能数据

- **代码总量**: 4,275行
- **组件总数**: 27个
- **构建大小**: 650 kB (Gzip)
- **质量评分**: 95/100

## 🌐 浏览器兼容性

Chrome 90+, Firefox 88+, Safari 14+, Edge 90+

## 📚 参考文档

- [Vue 3文档](https://cn.vuejs.org/)
- [Vite文档](https://cn.vitejs.dev/)
- [Ant Design Vue文档](https://www.antdv.com/)
- [Tailwind CSS v4文档](https://tailwindcss.com/docs)

**详细文档**: 见 `../../discuss/前端开发-测试与质量报告.md`

---

**最后更新**: 2025-11-14
**项目状态**: ✅ 开发完成
