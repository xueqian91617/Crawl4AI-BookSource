# 书源输出字段对比：to_legado_dict() vs github/bookSource.json

**目的**：列出当前 `BookSource.to_legado_dict()` 与 `github/bookSource.json` 单条书源在字段级上的差异，供对齐实现使用。  
**参考范围**：bookSource.json 前 50 条条目的顶层键与 rule* 子键并集。

---

## 一、顶层字段（单条书源根级）

### 1.1 当前 to_legado_dict() 会输出的顶层键

| 键名 | 来源 | 说明 |
|------|------|------|
| `bookSourceType` | 必有 | 与参考一致 |
| `bookSourceName` | 必有 | 与参考一致 |
| `bookSourceUrl` | 必有 | 与参考一致 |
| `searchUrl` | 必有 | 与参考一致 |
| `exploreUrl` | 必有 | 与参考一致 |
| `ruleSearch` | 有则输出 | 与参考一致 |
| `ruleBookInfo` | 有则输出 | 与参考一致 |
| `ruleToc` | 有则输出 | 与参考一致 |
| `ruleContent` | 有则输出 | 与参考一致 |
| `ruleExplore` | 有则输出 | 与参考一致 |
| `bookInfo` | 无 ruleBookInfo 时 | 参考中多为 rule*，少数保留扁平 |
| `toc` | 无 ruleToc 时 | 同上 |
| `content` | 无 ruleContent 时 | 同上 |
| `header` | 有则输出 | 参考中为字符串 JSON，我们为 dict，需确认 Legado 是否兼容 |
| `variable` | 有则输出 | 参考中常见为 `variableComment`（注释），我们为列表变量 |
| `filter` | 有则输出 | 与参考一致 |

### 1.2 bookSource.json 有、当前实现未输出的顶层键

| 键名 | 类型/示例 | 说明 |
|------|-----------|------|
| `bookSourceComment` | string | 书源说明/备注，可为多行 |
| `bookSourceGroup` | string | 分组名，如 "小说 书源" |
| `bookUrlPattern` | string | 书籍 URL 正则，用于识别是否属于本站 |
| `customOrder` | number | 自定义排序，如 -7、0 |
| `enabled` | boolean | 是否启用，参考中多为 true |
| `enabledCookieJar` | boolean | 是否启用 Cookie 罐 |
| `enabledExplore` | boolean | 是否启用发现 |
| `lastUpdateTime` | number | 最后更新时间戳（毫秒） |
| `respondTime` | number | 响应时间（毫秒） |
| `weight` | number | 权重，如 0 |
| `loginUrl` | string | 登录页 URL 或登录脚本 |
| `loginUi` | string | 登录界面配置（如 JSON 字符串） |
| `loginCheckJs` | string | 登录检查 JS |
| `jsLib` | string | 全局 JS 库，复杂书源常用 |
| `concurrentRate` | string | 并发限制 |
| `coverDecodeJs` | string | 封面解码 JS |
| `exploreScreen` | string | 发现页配置 |
| `variableComment` | string | 变量说明/注释 |

### 1.3 命名或类型差异

| 项目 | 当前实现 | bookSource.json | 建议 |
|------|----------|-----------------|------|
| 书源名 | `bookSourceName` 常为 URL | 多为可读名称（如「番茄小说（优+++）」） | 若有站点名/标题，优先用站点名 |
| `header` | dict | 多为 JSON 字符串 | 若 Legado 只认字符串，序列化后再输出 |
| `exploreUrl` | 字符串（可为 JSON 数组序列化） | 多为 JSON 数组字符串或 @js 脚本 | 格式与参考保持一致（数组或脚本） |

---

## 二、ruleBookInfo 子字段

### 2.1 当前 _build_rule_book_info() 会输出的键

| 键名 | 说明 |
|------|------|
| `name` | 书名选择器 |
| `author` | 作者选择器 |
| `coverUrl` | 封面选择器 |
| `intro` | 简介选择器 |
| `tocUrl` | 目录页链接选择器 |
| `kind` | 分类/状态（若有） |
| `lastChapter` | 最新章节（若有） |
| `wordCount` | 字数（若有） |

### 2.2 bookSource.json 有、当前实现未输出的 ruleBookInfo 键

| 键名 | 说明 |
|------|------|
| `canReName` | 是否可重命名，如 "true" |
| `init` | 详情页初始化脚本（@js），用于先请求再解析 |

---

## 三、ruleToc 子字段

### 3.1 当前 _build_rule_toc() 会输出的键

| 键名 | 说明 |
|------|------|
| `chapterList` | 章节列表选择器 |
| `chapterName` | 章节名选择器 |
| `chapterUrl` | 章节链接选择器 |

### 3.2 bookSource.json 有、当前实现未输出的 ruleToc 键

| 键名 | 说明 |
|------|------|
| `isVolume` | 是否卷（分卷） |
| `updateTime` | 更新时间选择器/表达式 |
| `isVip` | 是否 VIP 章节 |
| `nextTocUrl` | 下页目录 URL |
| `preUpdateJs` | 目录页前置更新 JS |

---

## 四、ruleContent 子字段

### 4.1 当前 _build_rule_content() 会输出的键

| 键名 | 说明 |
|------|------|
| `content` | 正文选择器（可带 ## 过滤） |
| `imageStyle` | 图片样式，如 "FULL" |

### 4.2 bookSource.json 有、当前实现未输出的 ruleContent 键

| 键名 | 说明 |
|------|------|
| `replaceRegex` | 正文替换正则 |
| `sourceRegex` | 源正则 |
| `nextContentUrl` | 下一页正文 URL |
| `title` | 正文标题选择器 |
| `imageDecode` | 图片解码 |
| `webJs` | 页面 JS |

---

## 五、ruleSearch 子字段

### 5.1 当前 _build_rule_search() 会输出的键

| 键名 | 说明 |
|------|------|
| `bookList` | 搜索结果列表选择器 |
| `bookUrl` | 单本书链接选择器 |
| `name` | 书名选择器 |
| `author` | 作者选择器 |
| `coverUrl` | 封面选择器 |
| `lastChapter` | 最新章节选择器 |
| `kind` | 分类选择器 |

### 5.2 bookSource.json 有、当前实现未输出的 ruleSearch 键

| 键名 | 说明 |
|------|------|
| `intro` | 简介选择器 |
| `wordCount` | 字数选择器 |
| `checkKeyWord` | 校验关键词 URL（用于调试/检测） |

---

## 六、ruleExplore 子字段

### 6.1 当前 _build_rule_explore() 会输出的键

| 键名 | 说明 |
|------|------|
| `bookList` | 发现列表选择器 |
| `bookUrl` | 书籍链接选择器 |
| `name` | 书名选择器 |
| `author` | 作者选择器 |
| `coverUrl` | 封面选择器 |
| `intro` | 简介选择器 |
| `kind` | 分类选择器 |
| `lastChapter` | 最新章节选择器 |

### 6.2 bookSource.json 有、当前实现未输出的 ruleExplore 键

| 键名 | 说明 |
|------|------|
| `wordCount` | 字数选择器 |

当前实现已覆盖参考中常见的 ruleExplore 键，仅缺 `wordCount`。

---

## 七、差异汇总（实现优先级建议）

### 高优先级（影响导入与基本使用）

1. **顶层必出字段**：为单条书源补全参考中常见且 Legado 可能依赖的字段：
   - `enabled`（默认 true）
   - `enabledExplore`（默认 true）
   - `enabledCookieJar`（默认 false）
   - `weight`（默认 0）
   - `bookSourceComment`（可为空字符串）
   - `bookSourceGroup`（可为空或默认分组）
   - `lastUpdateTime`（生成时时间戳）
   - `bookUrlPattern`（可选，可由 bookSourceUrl 推导或留空）

2. **ruleSearch 子字段**：补充 `intro`、`wordCount`（若提取器有则输出）。

3. **ruleToc 子字段**：补充 `isVolume`、`updateTime`（若提取器有则输出）。

### 中优先级（与参考格式一致）

4. **顶层可选**：`customOrder`、`respondTime`、`loginUrl`、`header` 格式（若需与参考一致则 header 用字符串）。

5. **ruleBookInfo**：`canReName`、`init`（多数为高级用法，可后补）。

6. **ruleContent**：`replaceRegex`（当前已有 filter_regex 时已并入 content##，可再确认是否单独输出 replaceRegex）。

### 低优先级（复杂书源才用）

7. **jsLib / loginUi / loginCheckJs / coverDecodeJs / exploreScreen / variableComment** 等，按需在后续迭代中支持。

---

## 八、参考：bookSource.json 顶层键全集（前 50 条并集）

```
bookSourceComment, bookSourceGroup, bookSourceName, bookSourceType, bookSourceUrl,
bookUrlPattern, concurrentRate, coverDecodeJs, customOrder, enabled, enabledCookieJar,
enabledExplore, exploreScreen, exploreUrl, header, jsLib, lastUpdateTime, loginCheckJs,
loginUi, loginUrl, respondTime, ruleBookInfo, ruleContent, ruleExplore, ruleSearch,
ruleToc, searchUrl, variableComment, weight
```

## 九、参考：各 rule* 子键并集

- **ruleBookInfo**: author, canReName, coverUrl, init, intro, kind, lastChapter, name, tocUrl, wordCount  
- **ruleToc**: chapterList, chapterName, chapterUrl, isVip, isVolume, nextTocUrl, preUpdateJs, updateTime  
- **ruleContent**: content, imageDecode, imageStyle, nextContentUrl, replaceRegex, sourceRegex, title, webJs  
- **ruleSearch**: author, bookList, bookUrl, checkKeyWord, coverUrl, intro, kind, lastChapter, name, wordCount  
- **ruleExplore**: author, bookList, bookUrl, coverUrl, intro, kind, lastChapter, name, wordCount  
