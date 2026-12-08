# 跳房子大冒險｜3D 網頁遊戲完整原始碼

## 檔案結構
- `index.html`：網頁入口
- `styles.css`：介面樣式
- `src/main.js`：Three.js 3D 場景、棋盤、玩家、骰子與四個挑戰關卡的程式碼
- `單檔版.html`：可直接開啟的單一 HTML 版本
- `README.md`：使用說明

## 執行方式
1. 解壓縮整個資料夾。
2. 建議用 Chrome 或 Edge 開啟 `index.html`。
3. 本遊戲透過 CDN 載入 Three.js，因此需要網路連線。

若瀏覽器不允許以 `file://` 載入 JavaScript 模組，可在資料夾內開啟終端機執行：
- Windows：`py -m http.server 8000`
- macOS/Linux：`python3 -m http.server 8000`

再開啟 `http://localhost:8000`。

## 操作
- 主遊戲：選擇 1～4 位玩家，按「開始遊戲」，再按「擲骰子」。
- 3D 視角：滑鼠拖曳旋轉，滾輪縮放。
- 電流急急棒：滑鼠或觸控沿通道移動。
- 接金幣：左右方向鍵或畫面按鈕。
- 找不同：點選兩個不同表情。
- 迷宮：方向鍵、W/A/S/D 或畫面方向按鈕。

## 注意
此專案是前端 HTML/CSS/JavaScript，不需要 Flask 或 Python 套件。Python 只是在部分瀏覽器限制下提供本機靜態伺服器的替代啟動方式。
