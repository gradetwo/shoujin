# 宣和瘦金 · Xuanhe Shoujin (V28.2)

> 宋徽宗趙佶瘦金體統一骨架六字重開源中文字庫 — **「骨力為魂，鋒芒為形，氣韻為神」**  
> 在線試打與展示站：**https://shoujin.wangda.today**

![宣和瘦金 V28.2 前後對比樣張](specimens/xuanhe_shoujin_v28_2_before_after_comparison.png)

## 字重體系與光學規格（共 62,898 字形）

| 字重檔案 | 中文名稱 | `usWeightClass` | 風格路線 / 定位 | 適用場景 |
| :--- | :--- | :---: | :--- | :--- |
| `XuanheShoujin-Light` | 細體 | 300 | 精雅小字路線 | 詩詞引言、大字展陳、雅致副標 |
| `XuanheShoujin-Regular` | 常規 | 400 | 精雅小字路線 | 書封、標題、18px 以上印刷與螢幕展示 |
| `XuanheShoujin-Text` | **正文** | 400 | 正文閱讀強化 | **12px–18px 長篇正文閱讀**（細筆加固、中宮舒朗） |
| `XuanheShoujin-Medium` | 中等 | 500 | 精雅小字路線 | 導語、章節小標、重點強調 |
| `XuanheShoujin-Display` | **大字** | 600 | 《穠芳詩帖》雄勁大字路線 | 展陳主標題、海報、招牌、卷首題字 |
| `XuanheShoujin-Bold` | 粗體 | 700 | 精雅加粗路線 | 主標題、海報、品牌字標 |

## 字符集與 OpenType 特性

- **簡繁雙標 100.0% 覆蓋**：每款收錄 **10,483 字形**（9,875 漢字），涵蓋 **GB2312 `6,763/6,763`（100.0%）** 與 **Big5 一級常用字 `5,401/5,401`（100.0%）**，含《赤壁賦》《穠芳詩帖》古籍原典用字（`穠 秾 泝 嫋 峯 羣`）。
- **完整 OpenType 排印**：
  - `calt`：高頻字連用異體避重複
  - `ss01`：《穠芳詩帖》行楷游絲牽帶
  - `tnum`：`520u` 統一進寬等寬數字
  - `kern`：51 組西文光學字偶距
  - `vert` / `vrt2` / `vhal` / `vpal`：古籍豎排標點替換與擠壓
  - `halt` / `palt`：橫排標點半寬與比例擠壓

## 網頁快速引入

```html
<link rel="stylesheet" href="css/xuanhe-shoujin.css">
```

```css
body { font-family: 'Xuanhe Shoujin Text', serif; font-feature-settings: "calt" 1, "kern" 1; }
h1   { font-family: 'Xuanhe Shoujin', serif; font-weight: 700; }
.poem-vertical { writing-mode: vertical-rl; font-feature-settings: "vert" 1, "vpal" 1, "ss01" 1; }
```

## 授權協議

- **漢字與中文標點**：Arphic Public License (1999)（基於 Make Me a Hanzi 筆畫骨架構建）
- **西文、數字與符號**：Bitstream Vera / Public Domain（基於 DejaVu Serif，無 SIL OFL 1.1 混用）
- **腳本與網頁代碼**：MIT License

## V28.2 更新說明

- **18 組宋徽宗真跡偏旁實廓精選庫 + 護細線 SDF 墨重均衡**：經六字重逐字視覺質檢，汰除所有易糊洞或斷筆的真跡部首（如 `雨_top`、`釒_left`、`心_bottom`、`白_left`、`羽_top` 等），精選保留 18 組零斷筆、高辨識度真跡偏旁（覆蓋 3,208 字 / 33.5%），並引入保護細筆（`<= 1.8px`）的分部首 SDF 減重與字重聯動調節。
- **字內左右均墨與呼吸間隙優化**：限定真跡偏旁僅作用於頂層主構件以消除深層擠壓（如 `恕 / 婆 / 想 / 露`）；對 `糹_left`、`巾_left` 進一步瘦身以與右旁均墨（如 `絹 / 網 / 編 / 帖 / 帳 / 幅`）；校正 `言_left` 上部結構對齊（如 `語 / 詩 / 詞 / 記 / 論 / 評 / 謝`）；放寬左右結構呼吸保護間距至 `18.0 UPM`（如 `味 / 扣 / 湖`）。
- **全字庫稀疏字均衡與標點精修**：提升三畫稀疏字光學均衡上限（如 `之 / 上 / 下 / 三 / 公`），並重製間隔號 `·`（`U+00B7`）字寬與居中視覺比例。

## V28.1 更新說明

- **長捺 / 平捺平出鋒重構**：徹底區分長捺/平捺與反捺點，按實後水平向右拉出銳利燕尾出鋒，消除頓頭反捺感。
- **橫畫與鋒芒細節升級**：所有長、短橫畫均恢復 42°–45° 斜切起筆與回鋒頓筆，增強中段細勁提按微拱；同步銳化撇尾與懸針豎。
- **雙路線光學架構**：原有 5 檔定調為《瑞鶴圖》題跋 /《千字文》小字精雅風；新增第 6 檔 **`XuanheShoujin-Display`（600 大字版）**，專攻《穠芳詩帖》大字雄勁展陳。
