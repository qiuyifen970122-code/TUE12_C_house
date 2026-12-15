# 3D 跳房子桌遊

## 功能
- 保留原本 1～9 格路線、玩家人數、擲骰子與四項挑戰。
- 棋盤改為 1～9 號立體四方體箱子。
- 完成四項挑戰並抵達第 9 格，顯示「恭喜過關！」。

## Windows 本機啟動
1. 安裝 Python 3.10 以上版本。
2. 在此資料夾開啟命令提示字元。
3. 執行：`py -m pip install -r requirements.txt`
4. 執行：`py app.py`
5. 瀏覽器開啟：`http://127.0.0.1:5000/`

Three.js 由 CDN 載入，因此遊玩時需要網路連線。

## Render 部署
- Build Command：`pip install -r requirements.txt`
- Start Command：`gunicorn app:app`
