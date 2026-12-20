import time
import akshare as ak
import pandas as pd

# 你常关注的活跃品种代码（主力连续一般为 品种代码 + 0）
SYMBOLS = [
    "RB0",  # 螺纹钢
    "HC0",  # 热轧卷板
    "I0",   # 铁矿石
    "JM0",  # 焦煤
    "CU0",  # 沪铜
    "AL0",  # 沪铝
    "AU0",  # 沪金
    "AG0",  # 沪银
    "SC0",  # 原油
    "TA0",  # PTA
    "MA0",  # 甲醇
    "M0",   # 豆粕
    "P0",   # 棕榈油
    "C0",   # 玉米
]

def screen_futures(symbols):
    results = []
    for sym in symbols:
        try:
            # 拉取新浪主力连续日K数据
            df = ak.futures_main_sina(symbol=sym)
            if df is None or len(df) < 60:
                continue

            # 统一列名并按日期升序
            df = df.sort_values("日期").reset_index(drop=True)
            close = df["收盘价"].astype(float)
            vol = df["成交量"].astype(float)

            # 计算均线和量比（当日成交量 / 近5日均量）
            ma20 = close.rolling(20).mean()
            ma60 = close.rolling(60).mean()
            vol_ma5 = vol.rolling(5).mean()

            last_close = close.iloc[-1]
            last_ma20 = ma20.iloc[-1]
            last_ma60 = ma60.iloc[-1]
            vol_ratio = vol.iloc[-1] / vol_ma5.iloc[-1] if vol_ma5.iloc[-1] > 0 else 0

            # 示例筛选条件：多头排列 + 温和放量(>1.2)
            if last_close > last_ma20 > last_ma60 and vol_ratio > 1.2:
                results.append({
                    "合约": sym,
                    "日期": df["日期"].iloc[-1],
                    "最新收盘": round(last_close, 2),
                    "MA20": round(last_ma20, 2),
                    "MA60": round(last_ma60, 2),
                    "量比(5日)": round(vol_ratio, 2),
                })

            time.sleep(0.3)  # 礼貌限速，防上游封IP
        except Exception as e:
            print(f"[跳过] {sym}: {e}")

    return pd.DataFrame(results)

if __name__ == "__main__":
    res_df = screen_futures(SYMBOLS)
    if res_df.empty:
        print("今日无符合条件的品种。")
    else:
        print("=== 符合多头趋势条件的期货品种 ===")
        print(res_df.to_string(index=False))
