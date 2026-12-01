# 跳房子 3D 網頁遊戲（Flask + Three.js）

## 執行環境
- Windows 10/11、Python 3.10+、Chrome/Edge 最新版
- Flask 3.x；Three.js 由 jsDelivr CDN 載入（首次執行需可連網）。無付費 API。

## Windows 啟動
```powershell
cd 3d-web
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py app.py
```
Chrome 開啟 http://127.0.0.1:5000 。停止伺服器按 Ctrl+C。

## 操作
1. 選擇 1–4 位玩家，可填玩家名稱，按開始遊戲。
2. 輪到玩家時按「擲骰子／重新挑戰」。若遇到尚未完成關卡，會開啟對應挑戰。
3. 電流急急棒：開始後滑鼠或觸控沿白色通道由綠點移至紅點。
4. 接金幣：← → 或左右按鈕控制籃子，15 秒接 5 枚。
5. 找不同：20 秒內找出兩個不同表情；點錯扣 2 秒。
6. 迷宮：方向鍵、WASD 或畫面方向按鈕，30 秒內到出口。
7. 挑戰失敗留在原格，下次自己的回合重新挑戰。先完成四關並抵達第 9 格獲勝。
8. 「切換俯視」、「自動運鏡」、「跳過演出」為場景檢視控制；本版演出以即時狀態更新為主。

## 規則來源核對
### 已採依據
- 期中報告 PDF 第 2 頁：1–4 人選棋、起點、擲骰、特殊格、四關依序、失敗留原地、抵達第 9 格勝利。
- `source-files/hopscotch_game.py`：作為可執行規則的優先依據。玩家 1–4 人；起始位置 0；骰子 1–6；位置 2 電流急急棒、3 接金幣、5 找不同、7 迷宮；遇未完成關卡會停在最早的關卡；失敗留在原地並在下次自己回合重試；擲骰最多到 9；四關完成且在 9 格獲勝。
- Python 關卡細節：電流急急棒不限時，通道半寬 15 px、起終點半徑 18 px；接金幣 15 秒、籃子左右移動、接滿 5 枚；找不同 20 秒、5×6 共 30 格、兩個異色表情、錯誤扣 2 秒；迷宮 13×13（6×6 迷宮單元）、上下左右、30 秒。

### 來源差異（未擅自混合）
| 來源 | 位置 | 寫法 | 本版處理 |
|---|---|---|---|
| 期中報告 | PDF p.2 | 特殊格前進／後退／挑戰，四關依序；未列出格位 | 保留一般原則，格位依 Python |
| Python Tkinter | `STAGES`、`App.take_turn` | 關卡在 2、3、5、7；無額外前進／後退格；遇未完成關卡即停 | 採用 |
| 隨附 HTML | `STAGES`、棋盤 HTML | 關卡位置 2、5、6、8；另有第 1、3、4 格前進及第 7 格後退效果；關卡 2–5–6–8 | 與 Python 互斥，不採用 |
| HTML 找不同 | `emojiGame()` | 點錯扣 2 秒 | 與 Python 相同 |
| Python 電流急急棒 | `WireGame` | 碰到通道外即失敗；不限時 | 採用 |
| 期中報告 p.3 | 電流急急棒 | 碰障礙失敗，未明訂計時 | 與 Python 不限時一致 |

### 待組員確認
- PDF p.2 提及前進／後退特殊格，但 Python 沒有實作；HTML 有不同格位與移動效果。需組員確認是否採 Python 原始版本或 HTML 版本。
- PDF p.2 的「四關依序」與 Python 的實際機制（沿路遇到最早未完成關卡即阻擋）不完全等同於固定順序鎖關；本版依 Python 程式。
- HTML 與 Python 對棋盤位置不同，本版採 Python 的 2、3、5、7。
- 電流急急棒報告稱障礙物，程式以游標到路徑線段的距離是否超過通道半寬判定。

## 技術架構
- `app.py`：Flask 狀態、擲骰、回合、隨機種子、迷宮生成、挑戰計時起點、通關與勝負判定。
- `templates/index.html`、`static/game.js`：介面、Three.js 場景、挑戰輸入與動畫。
- JSON API：`/api/start`、`/api/state`、`/api/roll`、`/api/challenge/start`、`/api/challenge/action`、`/api/restart`。
- 狀態包含版本號；挑戰以 UUID 識別，拒絕錯誤識別碼及錯誤階段操作。遊戲狀態保存在 Flask session（單一瀏覽器工作階段）。

## 測試
```powershell
py -m unittest discover -s tests -v
```
測試涵蓋開局人數邊界、骰子路徑阻擋、挑戰識別碼、關卡成功與勝利流程（使用測試客戶端）。

## 已知限制／未完成驗證
- Three.js 使用 CDN，離線環境需改放本機 Three.js 檔案。
- 電流急急棒前端回傳完成／失敗事件；目前 Flask 驗證挑戰 ID 與進行階段，但沒有逐點重播整條游標軌跡。接金幣以客戶端計算接住數後回傳，伺服器檢查挑戰時間與分數門檻，並非逐幀物理模擬。
- 找不同答案索引與迷宮牆格由 Flask 產生，伺服器核對答案／完整迷宮路徑。
- 尚未在實際 Windows Chrome 環境完成 Playwright／人工端到端驗收；此執行環境未提供可確認的 Windows Chrome 畫面截圖。請依上述啟動指令在 Windows 實測。
- 本專案包含來源附件副本於 `source-files/`，原上傳附件不會被修改。

### 開發容器檢查紀錄
- `python -m py_compile app.py tests/test_game.py`：通過。
- `python -m unittest discover -s tests -v`：未能執行測試案例，因目前製作容器未安裝 Flask，且無法連線套件索引安裝依賴；請在 Windows 依 requirements.txt 安裝後執行。
- `node --check static/game.js`：此環境未提供 Node.js，未能執行 JavaScript 語法檢查。
- 自動運鏡開關會將鏡頭水平焦點輕微移向目前玩家；「跳過演出」會令棋子立即套用伺服器位置，不播放平滑位移。事件專屬的完整多鏡頭演出、粒子效果與畫面截圖尚未完成。
