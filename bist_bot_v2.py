# ╔══════════════════════════════════════════════════════════════════╗
# ║   BIST TELEGRAM BOT — Üçlü Tarayıcı + Dip Tarayıcı + Grafik   ║
# ╚══════════════════════════════════════════════════════════════════╝

import os, io, logging, asyncio, warnings
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import yfinance as yf
from scipy.signal import argrelextrema
import pytz
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

warnings.filterwarnings("ignore")
logging.basicConfig(format='%(asctime)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── AYARLAR ──────────────────────────────────────────────────────
TOKEN      = os.environ.get("BOT_TOKEN", "8576671041:AAEFJfiedrko4nJYdnNmdkbpDKNXkkVnYS8")
TURKEY_TZ  = pytz.timezone("Europe/Istanbul")

# ─── RENKLER ──────────────────────────────────────────────────────
BG=′#0a0e1a′;PANEL=′#0d1425′;GREEN=′#00e5b0′;RED=′#ff3d5a′
YELLOW=′#ffc843′;ORANGE=′#ff8c42′;BLUE=′#4db8ff′;PURPLE=′#a78bfa′;MUTED=′#3d5a7a′;TEXT=′#ddeeff′

# ─── 626 HİSSE LİSTESİ ───────────────────────────────────────────
SEMBOLLER = [
    "A1CAP","A1YEN","ACSEL","ADEL","ADESE","ADGYO","AEFES","AFYON","AGESA","AGHOL",
    "AGROT","AGYO","AHGAZ","AHSGY","AKBNK","AKCNS","AKENR","AKFGY","AKFIS","AKFYE",
    "AKGRT","AKHAN","AKMGY","AKSA","AKSEN","AKSGY","AKSUE","AKYHO","ALARK","ALBRK",
    "ALCAR","ALCTL","ALFAS","ALGYO","ALKA","ALKIM","ALKLC","ALTNY","ALVES","ANELE",
    "ANGEN","ANHYT","ANSGR","ARCLK","ARDYZ","ARENA","ARFYE","ARMGD","ARSAN","ARTMS",
    "ARZUM","ASELS","ASGYO","ASTOR","ASUZU","ATAGY","ATAKP","ATATP","ATATR","ATEKS",
    "ATLAS","ATSYH","AVGYO","AVHOL","AVOD","AVPGY","AVTUR","AYCES","AYDEM","AYEN",
    "AYES","AYGAZ","AZTEK","BAGFS","BAHKM","BAKAB","BALAT","BALSU","BANVT","BARMA",
    "BASCM","BASGZ","BAYRK","BEGYO","BERA","BESLR","BESTE","BEYAZ","BFREN","BIENY",
    "BIGEN","BIGTK","BIMAS","BINBN","BINHO","BIOEN","BIZIM","BJKAS","BLCYT","BLUME",
    "BMSCH","BMSTL","BNTAS","BOBET","BORLS","BORSK","BOSSA","BRISA","BRKO","BRKSN",
    "BRKVY","BRLSM","BRMEN","BRSAN","BRYAT","BSOKE","BTCIM","BUCIM","BULGS","BURCE",
    "BURVA","BVSAN","BYDNR","CANTE","CASA","CATES","CCOLA","CELHA","CEMAS","CEMTS",
    "CEMZY","CEOEM","CGCAM","CIMSA","CLEBI","CMBTN","CMENT","CONSE","COSMO","CRDFA",
    "CRFSA","CUSAN","CVKMD","CWENE","DAGI","DAPGM","DARDL","DCTTR","DENGE","DERHL",
    "DERIM","DESA","DESPC","DEVA","DGATE","DGGYO","DGNMO","DIRIT","DITAS","DMRGD",
    "DMSAS","DNISI","DOAS","DOCO","DOFER","DOFRB","DOGUB","DOHOL","DOKTA","DSTKF",
    "DUNYH","DURDO","DURKN","DYOBY","DZGYO","EBEBK","ECILC","ECOGR","ECZYT","EDATA",
    "EDIP","EFOR","EGEEN","EGEGY","EGEPO","EGGUB","EGPRO","EGSER","EKGYO","EKIZ",
    "EKOS","EKSUN","ELITE","EMKEL","EMNIS","ENDAE","ENERY","ENJSA","ENKAI","ENSRI",
    "ENTRA","EPLAS","ERBOS","ERCB","EREGL","ERSU","ESCAR","ESCOM","ESEN","ETILR",
    "ETYAT","EUHOL","EUKYO","EUPWR","EUREN","EUYO","EYGYO","FADE","FENER","FLAP",
    "FMIZP","FONET","FORMT","FORTE","FRIGO","FRMPL","FROTO","FZLGY","GARAN","GARFA",
    "GATEG","GEDIK","GEDZA","GENIL","GENTS","GEREL","GESAN","GIPTA","GLBMD","GLCVY",
    "GLDTR","GLRMK","GLRYH","GLYHO","GMSTR","GMTAS","GOKNR","GOLTS","GOODY","GOZDE",
    "GRNYO","GRSEL","GRTHO","GSDDE","GSDHO","GSRAY","GUBRF","GUNDG","GWIND","GZNMI",
    "HALKB","HALKS","HATEK","HATSN","HDFGS","HEDEF","HEKTS","HKTM","HLGYO","HOROZ",
    "HRKET","HTTBT","HUBVC","HUNER","HURGZ","ICBCT","ICUGS","IDGYO","IEYHO","IHAAS",
    "IHEVA","IHGZT","IHLAS","IHLGM","IHYAY","IMASM","INDES","INFO","INGRM","INTEK",
    "INTEM","INVEO","INVES","ISATR","ISBIR","ISBTR","ISCTR","ISDMR","ISFIN","ISGLK",
    "ISGSY","ISGYO","ISIST","ISKPL","ISKUR","ISMEN","ISSEN","ISYAT","IZENR","IZFAS",
    "IZINV","IZMDC","JANTS","KAPLM","KAREL","KARSN","KARTN","KATMR","KAYSE","KBORU",
    "KCAER","KCHOL","KENT","KERVN","KFEIN","KGYO","KIMMR","KLGYO","KLKIM","KLMSN",
    "KLNMA","KLRHO","KLSER","KLSYN","KLYPV","KMPUR","KNFRT","KOCMT","KONKA","KONTR",
    "KONYA","KOPOL","KORDS","KOTON","KRDMA","KRDMB","KRDMD","KRGYO","KRONT","KRPLS",
    "KRSTL","KRTEK","KRVGD","KSTUR","KTLEV","KTSKR","KUTPO","KUVVA","KUYAS","KZBGY",
    "KZGYO","LIDER","LIDFA","LILAK","LINK","LKMNH","LMKDC","LOGO","LRSHO","LUKSK",
    "LYDHO","LYDYE","MAALT","MACKO","MAGEN","MAKIM","MAKTK","MANAS","MARBL","MARKA",
    "MARMR","MARTI","MAVI","MEDTR","MEGAP","MEGMT","MEKAG","MEPET","MERCN","MERIT",
    "MERKO","METRO","MEYSU","MGROS","MHRGY","MIATK","MMCAS","MNDRS","MNDTR","MOBTL",
    "MOGAN","MOPAS","MPARK","MRGYO","MRSHL","MSGYO","MTRKS","MTRYO","MZHLD","NATEN",
    "NETAS","NETCD","NIBAS","NPTLR","NTGAZ","NTHOL","NUGYO","NUHCM","OBAMS","OBASE",
    "ODAS","ODINE","OFSYM","ONCSM","ONRYT","ORCAY","ORGE","ORMA","OSMEN","OSTIM",
    "OTKAR","OTTO","OYAKC","OYAYO","OYLUM","OYYAT","OZATD","OZGYO","OZKGY","OZRDN",
    "OZSUB","OZYSR","PAGYO","PAHOL","PAMEL","PAPIL","PARSN","PASEU","PATEK","PCILT",
    "PEKGY","PENGD","PENTA","PETKM","PETUN","PGSUS","PINSU","PKART","PKENT","PLTUR",
    "PNLSN","PNSUT","POLHO","POLTK","PRDGS","PRKAB","PRKME","PRZMA","PSDTC","PSGYO",
    "QNBFK","QNBTR","RALYH","RAYSG","REEDR","RGYAS","RNPOL","RODRG","ROYAL","RTALB",
    "RUBNS","RUZYE","RYGYO","RYSAS","SAFKR","SAHOL","SAMAT","SANEL","SANFM","SANKO",
    "SARKY","SASA","SAYAS","SDTTR","SEGMN","SEGYO","SEKFK","SEKUR","SELEC","SELVA",
    "SERNT","SEYKM","SILVR","SISE","SKBNK","SKTAS","SMART","SMRTG","SMRVA","SNGYO",
    "SNICA","SNPAM","SODSN","SOKE","SOKM","SONME","SRVGY","SUMAS","SUNTK","SURGY",
    "SUWEN","TABGD","TARKM","TATEN","TATGD","TAVHL","TBORG","TCELL","TCKRC","TDGYO",
    "TEHOL","TEKTU","TERA","TEZOL","TGSAS","THYAO","TKFEN","TKNSA","TLMAN","TMPOL",
    "TMSN","TNZTP","TOASO","TRALT","TRCAS","TRENJ","TRGYO","TRHOL","TRILC","TRMET",
    "TSGYO","TSKB","TSPOR","TTKOM","TTRAK","TUCLK","TUKAS","TUPRS","TUREX","TURGG",
    "TURSG","UCAYM","UFUK","ULAS","ULKER","ULUFA","ULUSE","ULUUN","UMPAS","UNLU",
    "USAK","VAKBN","VAKFA","VAKFN","VAKKO","VANGD","VBTYZ","VERTU","VERUS","VESBE",
    "VESTL","VKFYO","VKGYO","VKING","VRGYO","VSNMD","YAPRK","YATAS","YAYLA","YBTAS",
    "YEOTK","YESIL","YGGYO","YGYO","YIGIT","YKBNK","YKSLN","YONGA","YUNSA","YYAPI",
    "YYLGD","ZEDUR","ZELOT","ZERGY","ZGOLD","ZGYO","ZOREN","ZRGYO",
]

# ══════════════════════════════════════════════════════════════
#  TEKNİK FONKSİYONLAR
# ══════════════════════════════════════════════════════════════

def indir(ticker, start, end, interval, deneme=3):
    for _ in range(deneme):
        try:
            df = yf.download(ticker, start=start, end=end, interval=interval,
                             progress=False, auto_adjust=True, timeout=15)
            if df is not None and len(df) >= 50:
                df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
                return df
        except: pass
    return None

def hesapla_rsi(close, period=14):
    delta = close.diff()
    gain  = delta.clip(lower=0).ewm(com=period-1, min_periods=period).mean()
    loss  = (-delta.clip(upper=0)).ewm(com=period-1, min_periods=period).mean()
    return 100 - (100 / (1 + gain / (loss + 1e-10)))

def hesapla_adx(high, low, close, period=14):
    tr   = pd.concat([high-low,(high-close.shift()).abs(),(low-close.shift()).abs()],axis=1).max(axis=1)
    atr  = tr.rolling(period).mean()
    up   = high.diff(); dn = -low.diff()
    pdm  = up.where((up>dn)&(up>0),0); ndm = dn.where((dn>up)&(dn>0),0)
    pdi  = 100*pdm.rolling(period).mean()/(atr+1e-10)
    ndi  = 100*ndm.rolling(period).mean()/(atr+1e-10)
    dx   = 100*(pdi-ndi).abs()/(pdi+ndi+1e-10)
    return dx.rolling(period).mean(), pdi, ndi

def hesapla_mfi(high, low, close, volume, period=14):
    tp  = (high+low+close)/3; rmf = tp*volume
    pos = rmf.where(tp>tp.shift(),0); neg = rmf.where(tp<tp.shift(),0)
    mr  = pos.rolling(period).sum()/(neg.rolling(period).sum()+1e-10)
    return 100-(100/(1+mr))

def hesapla_atr(high, low, close, period=14):
    tr = pd.concat([high-low,(high-close.shift()).abs(),(low-close.shift()).abs()],axis=1).max(axis=1)
    return tr.rolling(period).mean()

def hesapla_kama(close, period=10, fast=2, slow=30):
    fast_sc=2/(fast+1); slow_sc=2/(slow+1)
    kama = close.copy()
    for i in range(period, len(close)):
        direction  = abs(close.iloc[i]-close.iloc[i-period])
        volatility = sum(abs(close.iloc[j]-close.iloc[j-1]) for j in range(i-period+1,i+1))
        er  = direction/volatility if volatility!=0 else 0
        sc  = (er*(fast_sc-slow_sc)+slow_sc)**2
        kama.iloc[i] = kama.iloc[i-1]+sc*(close.iloc[i]-kama.iloc[i-1])
    return kama

def hesapla_macd(close, fast=12, slow=26, signal=9):
    ema_f = close.ewm(span=fast,adjust=False).mean()
    ema_s = close.ewm(span=slow,adjust=False).mean()
    macd  = ema_f-ema_s
    sig   = macd.ewm(span=signal,adjust=False).mean()
    return macd, sig, macd-sig

def pivot_high(arr, left, right):
    pivots=[]
    for i in range(left,len(arr)-right):
        if arr[i]==max(arr[i-left:i+right+1]): pivots.append((i,arr[i]))
    return pivots

def pivot_low(arr, left, right):
    pivots=[]
    for i in range(left,len(arr)-right):
        if arr[i]==min(arr[i-left:i+right+1]): pivots.append((i,arr[i]))
    return pivots

def hesapla_poc_val(high, low, close, volume, period=100, bins=20, va_pct=0.70):
    n=min(period,len(close)); hi=high.iloc[-n:].max(); lo=low.iloc[-n:].min()
    if hi==lo: return float(close.iloc[-1]), float(close.iloc[-1])
    step=(hi-lo)/bins; bin_vols=np.zeros(bins)
    for i in range(n):
        idx=int((float((high.iloc[-n+i]+low.iloc[-n+i]+close.iloc[-n+i])/3)-lo)/step)
        idx=max(0,min(bins-1,idx)); bin_vols[idx]+=float(volume.iloc[-n+i])
    poc_bin=np.argmax(bin_vols); poc=lo+(poc_bin+0.5)*step
    total=bin_vols.sum(); target=total*va_pct
    va_bins=set([poc_bin]); va_vol=bin_vols[poc_bin]; lp=poc_bin-1; hp=poc_bin+1
    while va_vol<target:
        al=bin_vols[lp] if lp>=0 else 0; ah=bin_vols[hp] if hp<bins else 0
        if al==0 and ah==0: break
        if ah>=al: va_bins.add(hp); va_vol+=ah; hp+=1
        else:      va_bins.add(lp); va_vol+=al; lp-=1
    val=lo+min(va_bins)*step
    return poc, val

# Formasyon fonksiyonları
def cift_dip(high_a, low_a, close_a):
    pl=pivot_low(low_a,5,5); ph=pivot_high(high_a,5,5)
    if len(pl)<2: return False
    l1i,l1v=pl[-2]; l2i,l2v=pl[-1]
    if abs(l1v-l2v)/(l1v+1e-10)>0.03: return False
    ph_ara=[v for i,v in ph if l1i<i<l2i]
    if not ph_ara: return False
    return float(close_a[-1])>max(ph_ara)*0.98

def ters_obo(high_a, low_a, close_a):
    pl=pivot_low(low_a,8,8); ph=pivot_high(high_a,8,8)
    if len(pl)<3: return False
    l1i,l1v=pl[-3]; l2i,l2v=pl[-2]; l3i,l3v=pl[-1]
    if not(l2v<l1v and l2v<l3v): return False
    if abs(l1v-l3v)/(l1v+1e-10)>0.15: return False
    ph_ara=[v for i,v in ph if l1i<i<l3i]
    if not ph_ara: return False
    return float(close_a[-1])>np.mean(ph_ara)*0.98

def bullish_engulfing(open_a, close_a, volume_a):
    o1,c1=float(open_a[-1]),float(close_a[-1])
    o2,c2=float(open_a[-3]),float(close_a[-3])
    v1=float(volume_a[-1]); vo=float(np.mean(volume_a[-22:-2]))
    return o2>c2 and c1>o1 and c1>o2 and o1<c2 and v1>vo*1.2

def hammer(high_a, low_a, open_a, close_a):
    h1,l1,o1,c1=float(high_a[-1]),float(low_a[-1]),float(open_a[-1]),float(close_a[-1])
    govde=abs(c1-o1); alt=min(o1,c1)-l1; ust=h1-max(o1,c1); top=h1-l1
    if top<1e-10 or alt<govde*2 or ust>govde*0.3: return False
    if (min(o1,c1)-l1)/top<0.6: return False
    kap=[float(close_a[i]) for i in range(-7,-2)]
    return kap[0]>kap[-1]

def alcalan_kama(high_a, low_a, close_a):
    ph=pivot_high(high_a,5,5); pl=pivot_low(low_a,5,5)
    if len(ph)<3 or len(pl)<3: return False
    ph3=ph[-3:]; pl3=pl[-3:]
    if not(ph3[0][1]>ph3[1][1]>ph3[2][1] and pl3[0][1]>pl3[1][1]>pl3[2][1]): return False
    if (pl3[0][1]-pl3[2][1])<=(ph3[0][1]-ph3[2][1]): return False
    return float(close_a[-1])>ph3[-1][1]*0.99

# ══════════════════════════════════════════════════════════════
#  ANA ANALİZ FONKSİYONU (Üçlü Tarayıcı)
# ══════════════════════════════════════════════════════════════

def analiz_uclu(ticker, interval="1d"):
    try:
        now = datetime.now(TURKEY_TZ)
        if interval=="1d":
            start=(now-timedelta(days=365)).strftime("%Y-%m-%d"); period_label="Günlük"
        elif interval=="4h":
            start=(now-timedelta(days=60)).strftime("%Y-%m-%d"); period_label="4 Saatlik"
        else:
            start=(now-timedelta(days=730)).strftime("%Y-%m-%d"); period_label="Haftalık"
        end=(now+timedelta(days=1)).strftime("%Y-%m-%d")

        df=indir(ticker,start,end,interval)
        if df is None or len(df)<60: return None

        if df.index.tz is None: df.index=df.index.tz_localize("UTC")
        df.index=df.index.tz_convert(TURKEY_TZ)

        close=df["Close"].astype(float); high=df["High"].astype(float)
        low=df["Low"].astype(float); open_=df["Open"].astype(float)
        volume=df["Volume"].astype(float)
        close_a=close.values; high_a=high.values; low_a=low.values
        open_a=open_.values; volume_a=volume.values

        rsi_s=hesapla_rsi(close)
        adx_s,pdi_s,ndi_s=hesapla_adx(high,low,close)
        mfi_s=hesapla_mfi(high,low,close,volume)
        atr_s=hesapla_atr(high,low,close)
        kama_s=hesapla_kama(close)
        obv_s=(np.sign(close.diff())*volume).cumsum()
        obv_ema=obv_s.ewm(span=20).mean()
        vol_sma=volume.rolling(20).mean()
        ema21=close.ewm(span=21).mean(); ema50=close.ewm(span=50).mean()
        bb_mid=close.rolling(20).mean(); bb_std=close.rolling(20).std()
        bb_upper=bb_mid+2*bb_std; bb_lower=bb_mid-2*bb_std
        bb_width=(4*bb_std)/(bb_mid+1e-10)*100
        bb_width_avg=bb_width.rolling(50).mean()
        macd_l,macd_sig,macd_hist=hesapla_macd(close)

        c=float(close.iloc[-1]); r=float(rsi_s.iloc[-1])
        a=float(adx_s.iloc[-1]); m=float(mfi_s.iloc[-1])
        p=float(pdi_s.iloc[-1]); n_val=float(ndi_s.iloc[-1])
        v1=float(volume.iloc[-1]); vo1=float(vol_sma.iloc[-1])
        kama1=float(kama_s.iloc[-1])
        obv1=float(obv_s.iloc[-1]); obve1=float(obv_ema.iloc[-1])
        bw=float(bb_width.iloc[-1])
        bwa=float(bb_width_avg.iloc[-1]) if not np.isnan(float(bb_width_avg.iloc[-1])) else bw
        atr_val=float(atr_s.iloc[-1])
        poc,val=hesapla_poc_val(high,low,close,volume)
        vol_oran=v1/(vo1+1e-10)

        prev_h=float(high.iloc[-6:-1].max()); prev_l=float(low.iloc[-6:-1].min())
        prev_c=float(close.iloc[-2]); o1=float(open_.iloc[-1])
        h1_val=float(high.iloc[-1]); l1_val=float(low.iloc[-1])

        # ── 1. RALLİ+KAMA ──
        P1=v1>vo1*1.5; P2=h1_val>prev_h and l1_val>prev_l
        P3=obv1>obve1; P5=a>20 and p>n_val; P6=bw<bwa; P7=r>50
        ralli_skor=sum([P1,P2,P3,P5,P6,P7])
        K1=c>kama1; K2=l1_val<=kama1*1.02; K3=c>o1 and c>prev_c
        K4=(a>20 or m>50); K5=v1>vo1*1.2
        kama_skor=sum([K1,K2,K3,K4,K5])
        ralli_al=ralli_skor>=4 and kama_skor>=4

        # ── 2. FORMASYON ──
        form=[]
        if cift_dip(high_a,low_a,close_a): form.append("Çift Dip")
        if ters_obo(high_a,low_a,close_a): form.append("Ters OBO")
        if bullish_engulfing(open_a,close_a,volume_a): form.append("Engulfing")
        if hammer(high_a,low_a,open_a,close_a): form.append("Hammer")
        if alcalan_kama(high_a,low_a,close_a): form.append("Alçalan Kama")
        formasyon_al=len(form)>0

        # ── 3. PHASE RISK ──
        ph_list=pivot_high(high_a,10,5); pl_list=pivot_low(low_a,10,5)
        hh=hl=lh=ll=False
        if len(ph_list)>=2: hh=ph_list[-1][1]>ph_list[-2][1]; lh=ph_list[-1][1]<ph_list[-2][1]
        if len(pl_list)>=2: hl=pl_list[-1][1]>pl_list[-2][1]; ll=pl_list[-1][1]<pl_list[-2][1]

        faz_birikim=faz_kirilim=faz_trend=faz_dagitim=faz_duzeltme=0
        if bw<bwa*0.8: faz_birikim+=2
        if vol_oran<0.8: faz_birikim+=1
        if obv1>obve1 and c>float(close.iloc[-4]): faz_birikim+=1
        if abs(c-float(close.iloc[-11]))/c*100<3: faz_birikim+=1
        if c>float(bb_upper.iloc[-1]) and float(close.iloc[-2])<=float(bb_upper.iloc[-2]): faz_kirilim+=3
        if vol_oran>2.5: faz_kirilim+=2
        if bw>bwa*1.3: faz_kirilim+=1
        if hh and hl: faz_trend+=3
        if c>float(ema21.iloc[-1]) and float(ema21.iloc[-1])>float(ema50.iloc[-1]): faz_trend+=2
        if a>25 and p>n_val: faz_trend+=2
        if 50<r<70: faz_trend+=1
        if lh and not ll: faz_dagitim+=2
        if r>70: faz_dagitim+=2
        if vol_oran<0.7 and c>float(ema50.iloc[-1]): faz_dagitim+=2
        if c<float(close.iloc[-2]) and r>65: faz_dagitim+=1
        if ll and lh: faz_duzeltme+=3
        if c<float(ema21.iloc[-1]) and c<float(ema50.iloc[-1]): faz_duzeltme+=2
        if a>20 and n_val>p: faz_duzeltme+=2
        if r<45: faz_duzeltme+=1

        max_p=max(faz_birikim,faz_kirilim,faz_trend,faz_dagitim,faz_duzeltme)
        if faz_trend==max_p: faz="TREND"
        elif faz_kirilim==max_p: faz="KIRILIM"
        elif faz_birikim==max_p: faz="BİRİKİM"
        elif faz_dagitim==max_p: faz="DAĞITIM"
        else: faz="DÜZELTME"

        sessiz=vol_oran<1.5 and obv1>obve1 and c>float(close.iloc[-6]) and bw<bwa
        hacim_sp=vol_oran>2.5 and abs(c-o1)/o1*100>1.5

        skor=0
        if faz in("BİRİKİM","KIRILIM"): skor+=3
        elif faz=="TREND": skor+=2
        if sessiz: skor+=3
        elif hacim_sp and c>o1: skor+=2
        if 45<r<65: skor+=1
        if a>20 and p>n_val: skor+=1
        if 45<m<75: skor+=1
        if vol_oran>1.2: skor+=1
        if abs(c-poc)/poc*100<2: skor+=1
        if c>float(close.iloc[-4]) and float(volume.rolling(5).mean().iloc[-1])>float(vol_sma.iloc[-1])*1.1: skor+=1

        phase_al=(faz in("BİRİKİM","KIRILIM","TREND") and (sessiz or(hacim_sp and c>o1)) and skor>=7 and r<70 and a>20 and c>val)

        # SL/TP
        sl_atr=c-atr_val*1.5
        sl_pivot=float(pl_list[-1][1])*0.995 if pl_list else sl_atr
        sl=max(sl_atr,sl_pivot); sl_mes=c-sl
        tp2=c+sl_mes*2.0; rr=round((tp2-c)/(sl_mes+1e-10),1)

        al_sayisi=sum([ralli_al,formasyon_al,phase_al])
        bar_str=df.index[-1].strftime("%d.%m %H:%M") if interval=="4h" else df.index[-1].strftime("%d.%m.%Y")

        return {
            "sembol":ticker.replace(".IS",""),"bar":bar_str,"fiyat":round(c,2),
            "faz":faz,"skor":skor,"ralli":f"{ralli_skor}/6","kama":f"{kama_skor}/5",
            "formasyon":" + ".join(form[:2]) if form else "-","rsi":round(r,1),
            "adx":round(a,1),"mfi":round(m,1),"val":round(val,2),
            "sl":round(sl,2),"tp2":round(tp2,2),"rr":rr,
            "ralli_al":ralli_al,"form_al":formasyon_al,"phase_al":phase_al,
            "al_sayisi":al_sayisi,"df":df,"interval":interval,
            "macd_l":macd_l,"macd_sig":macd_sig,"macd_hist":macd_hist,
            "rsi_s":rsi_s,"atr_val":atr_val
        }
    except Exception as e:
        return None

# ══════════════════════════════════════════════════════════════
#  DİP TARAYICI
# ══════════════════════════════════════════════════════════════

def dip_tarama(ticker, interval="1d"):
    try:
        now=datetime.now(TURKEY_TZ)
        if interval=="1d":
            start=(now-timedelta(days=365)).strftime("%Y-%m-%d")
        elif interval=="4h":
            start=(now-timedelta(days=60)).strftime("%Y-%m-%d")
        else:
            start=(now-timedelta(days=730)).strftime("%Y-%m-%d")
        end=(now+timedelta(days=1)).strftime("%Y-%m-%d")

        df=indir(ticker,start,end,interval)
        if df is None or len(df)<60: return None

        if df.index.tz is None: df.index=df.index.tz_localize("UTC")
        df.index=df.index.tz_convert(TURKEY_TZ)

        close=df["Close"].astype(float); high=df["High"].astype(float)
        low=df["Low"].astype(float); open_=df["Open"].astype(float)
        volume=df["Volume"].astype(float)

        rsi=hesapla_rsi(close)
        adx,pdi,ndi=hesapla_adx(high,low,close)
        mfi=hesapla_mfi(high,low,close,volume)
        atr=hesapla_atr(high,low,close)
        vol_sma=volume.rolling(20).mean()
        bb_mid=close.rolling(20).mean(); bb_std=close.rolling(20).std()
        bb_lower=bb_mid-2*bb_std
        ema21=close.ewm(span=21).mean(); ema50=close.ewm(span=50).mean()
        obv=(np.sign(close.diff())*volume).cumsum()
        obv_ema=obv.ewm(span=20).mean()
        poc,val=hesapla_poc_val(high,low,close,volume)
        stoch_k=((close-low.rolling(14).min())/(high.rolling(14).max()-low.rolling(14).min()+1e-10))*100
        stoch_d=stoch_k.rolling(3).mean()
        macd_l,macd_sig,_=hesapla_macd(close)

        c=float(close.iloc[-1]); r=float(rsi.iloc[-1])
        a=float(adx.iloc[-1]); m=float(mfi.iloc[-1])
        v1=float(volume.iloc[-1]); vo1=float(vol_sma.iloc[-1])
        atr_val=float(atr.iloc[-1])
        sk=float(stoch_k.iloc[-1]); sd=float(stoch_d.iloc[-1])
        obv1=float(obv.iloc[-1]); obve1=float(obv_ema.iloc[-1])
        macd_val=float(macd_l.iloc[-1]); sig_val=float(macd_sig.iloc[-1])
        bb_low_val=float(bb_lower.iloc[-1])
        ema21_val=float(ema21.iloc[-1]); ema50_val=float(ema50.iloc[-1])

        # 52 haftalık dip
        low_52 = float(low.tail(252).min()) if len(low)>=252 else float(low.min())
        dist_52 = (c-low_52)/low_52*100

        # Dip skoru
        dip_skor=0; dip_sinyaller=[]

        if r<30: dip_skor+=3; dip_sinyaller.append(f"RSI {r:.0f}🟢")
        elif r<40: dip_skor+=2; dip_sinyaller.append(f"RSI {r:.0f}🟡")

        if sk<20 and sd<20: dip_skor+=2; dip_sinyaller.append("Stoch Aşırı Satım🟢")
        elif sk<sd and sk<30: dip_skor+=1; dip_sinyaller.append("Stoch Düşük🟡")

        if c<=bb_low_val*1.02: dip_skor+=2; dip_sinyaller.append("BB Alt Bant🟢")

        if c<=val*1.03: dip_skor+=2; dip_sinyaller.append("VAL Bölgesi🟢")

        if dist_52<15: dip_skor+=2; dip_sinyaller.append(f"52H Dip+%{dist_52:.0f}🟢")
        elif dist_52<25: dip_skor+=1; dip_sinyaller.append(f"52H Dip+%{dist_52:.0f}🟡")

        if obv1>obve1: dip_skor+=1; dip_sinyaller.append("OBV Yükselen🟢")

        if macd_val>sig_val and float(macd_l.iloc[-2])<float(macd_sig.iloc[-2]):
            dip_skor+=2; dip_sinyaller.append("MACD Kesişim🟢")

        if v1>vo1*1.5 and c>float(close.iloc[-2]):
            dip_skor+=2; dip_sinyaller.append("Hacimli Toparlanma🟢")

        low_a=low.values; close_a=close.values; high_a=high.values
        if cift_dip(high_a,low_a,close_a):
            dip_skor+=3; dip_sinyaller.append("Çift Dip Formasyon🏆")

        pl_list=pivot_low(low_a,5,5)
        if pl_list and abs(c-pl_list[-1][1])/pl_list[-1][1]*100<3:
            dip_skor+=2; dip_sinyaller.append("Pivot Destek🟢")

        dip_al=dip_skor>=7 and r<50

        if not dip_al: return None

        bar_str=df.index[-1].strftime("%d.%m %H:%M") if interval=="4h" else df.index[-1].strftime("%d.%m.%Y")
        sl=c-atr_val*2; tp1=c+atr_val*2; tp2=c+atr_val*4
        rr=round((tp2-c)/(c-sl+1e-10),1)

        return {
            "sembol":ticker.replace(".IS",""),"bar":bar_str,"fiyat":round(c,2),
            "dip_skor":dip_skor,"sinyaller":dip_sinyaller[:4],
            "rsi":round(r,1),"stoch_k":round(sk,1),"adx":round(a,1),
            "dist_52":round(dist_52,1),"val":round(val,2),
            "sl":round(sl,2),"tp1":round(tp1,2),"tp2":round(tp2,2),"rr":rr,
            "df":df
        }
    except: return None

# ══════════════════════════════════════════════════════════════
#  GRAFİK ÇİZİMİ
# ══════════════════════════════════════════════════════════════

def grafik_ciz(r: dict) -> io.BytesIO:
    try:
        df=r["df"].tail(100).copy()
        close=df["Close"].astype(float); high=df["High"].astype(float)
        low=df["Low"].astype(float); open_=df["Open"].astype(float)
        volume=df["Volume"].astype(float)

        rsi_vals=hesapla_rsi(close)
        macd_l,macd_sig,macd_hist=hesapla_macd(close)
        ma20=close.rolling(20).mean(); ma50=close.rolling(50).mean()

        fig=plt.figure(figsize=(14,9),facecolor=BG)
        gs=GridSpec(4,1,figure=fig,height_ratios=[4,1,1,1],hspace=0.05)
        ax1=fig.add_subplot(gs[0]); ax2=fig.add_subplot(gs[1])
        ax3=fig.add_subplot(gs[2]); ax4=fig.add_subplot(gs[3])

        for ax in[ax1,ax2,ax3,ax4]:
            ax.set_facecolor(PANEL)
            ax.tick_params(colors=MUTED,labelsize=7)
            for sp in ax.spines.values(): sp.set_color(MUTED)
            ax.grid(axis='y',color='#1a2840',linewidth=0.4,alpha=0.6)

        x=np.arange(len(df))
        c_val=r.get("fiyat",float(close.iloc[-1]))

        # Entry/Stop bölgeleri
        sl=r.get("sl",c_val*0.95); tp2=r.get("tp2",c_val*1.1)
        ax1.axhspan(sl,c_val,alpha=0.05,color=RED)
        if tp2>c_val: ax1.axhspan(c_val,tp2,alpha=0.05,color=GREEN)

        # MA
        ax1.plot(x,ma20.values,color=BLUE,lw=1,alpha=0.8,label='MA20')
        ax1.plot(x,ma50.values,color=ORANGE,lw=1,alpha=0.8,label='MA50')

        # Çizgiler
        for val,col,lbl in[(c_val,BLUE,f'GİRİŞ {c_val:.2f}'),(sl,RED,f'STOP {sl:.2f}'),(tp2,GREEN,f'TP {tp2:.2f}')]:
            ax1.axhline(val,color=col,ls=':',lw=1.2,alpha=0.9)
            ax1.text(len(df)+1,val,lbl,color=col,fontsize=6.5,va='center',fontfamily='monospace',fontweight='bold')

        # Mumlar
        for i,(idx,row) in enumerate(df.iterrows()):
            o,h,l_,c_=float(row['Open']),float(row['High']),float(row['Low']),float(row['Close'])
            col=GREEN if c_>=o else RED
            ax1.plot([i,i],[l_,h],color=col,lw=0.8,alpha=0.8)
            ax1.bar(i,abs(c_-o),bottom=min(c_,o),color=col,width=0.6,alpha=0.85)

        ax1.legend(loc='upper left',facecolor=PANEL,labelcolor=MUTED,fontsize=7,framealpha=0.8)
        step=max(1,len(df)//8)
        ax1.set_xticks(x[::step])
        ax1.set_xticklabels([df.index[i].strftime('%d %b') for i in x[::step]],fontsize=6,color=MUTED)
        ax1.set_xlim(-2,len(df)+16)

        # Hacim
        vol_ma=volume.rolling(20).mean()
        for i,(idx,row) in enumerate(df.iterrows()):
            col=GREEN if float(row['Close'])>=float(row['Open']) else RED
            ax2.bar(i,float(row['Volume']),color=col,alpha=0.6,width=0.6)
        ax2.plot(x,vol_ma.values,color=TEXT,lw=1,alpha=0.7)
        ax2.set_ylabel('HACİM',color=MUTED,fontsize=6); ax2.set_xticks([]); ax2.set_xlim(-2,len(df)+16)

        # RSI
        ax3.axhline(70,color=RED,ls='--',lw=0.5,alpha=0.5)
        ax3.axhline(50,color=MUTED,ls='-',lw=0.3,alpha=0.3)
        ax3.axhline(30,color=GREEN,ls='--',lw=0.5,alpha=0.5)
        ax3.fill_between(x,70,100,alpha=0.07,color=RED)
        ax3.fill_between(x,0,30,alpha=0.07,color=GREEN)
        ax3.plot(x,rsi_vals.values,color=PURPLE,lw=1.2)
        ax3.set_ylim(0,100); ax3.set_ylabel('RSI',color=MUTED,fontsize=6)
        son_rsi=float(rsi_vals.iloc[-1])
        ax3.text(len(df)+1,son_rsi,f'{son_rsi:.0f}',color=RED if son_rsi>70 else GREEN if son_rsi<30 else YELLOW,fontsize=7,va='center',fontweight='bold')
        ax3.set_xticks([]); ax3.set_xlim(-2,len(df)+16)

        # MACD
        for i in range(len(macd_hist)):
            v=float(macd_hist.iloc[i]) if not pd.isna(macd_hist.iloc[i]) else 0
            ax4.bar(i,v,color=GREEN if v>=0 else RED,alpha=0.7,width=0.6)
        ax4.plot(x,macd_l.values,color=BLUE,lw=1.2)
        ax4.plot(x,macd_sig.values,color=ORANGE,lw=1.2)
        ax4.axhline(0,color=MUTED,lw=0.5,alpha=0.5)
        ax4.set_ylabel('MACD',color=MUTED,fontsize=6); ax4.set_xticks([]); ax4.set_xlim(-2,len(df)+16)

        # Başlık
        sembol=r.get("sembol",""); faz=r.get("faz",""); skor=r.get("skor","")
        form=r.get("formasyon",r.get("sinyaller",[""])[0] if r.get("sinyaller") else "")
        fig.suptitle(f'{sembol}.IS  ·  {c_val:.2f} TL  ·  {faz}  ·  Skor:{skor}\n{form}',
                     color=TEXT,fontsize=11,fontweight='bold',y=0.99,fontfamily='monospace')

        rr=r.get("rr","?")
        info=f'Entry: {c_val:.2f}  Stop: {sl:.2f}  TP: {tp2:.2f}  R/R: 1:{rr}'
        fig.text(0.5,0.01,info,ha='center',fontsize=8,color=TEXT,fontfamily='monospace',
                 bbox=dict(boxstyle='round,pad=0.3',facecolor=PANEL,edgecolor=MUTED,alpha=0.9))

        plt.tight_layout(rect=[0,0.04,1,0.97])
        buf=io.BytesIO()
        plt.savefig(buf,format='png',dpi=130,bbox_inches='tight',facecolor=BG)
        buf.seek(0); plt.close(fig)
        return buf
    except Exception as e:
        logger.error(f"Grafik hatası: {e}")
        return None

# ══════════════════════════════════════════════════════════════
#  TELEGRAM KOMUTLARI
# ══════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("""
🚀 *BIST TEKNİK ANALİZ BOTU*
━━━━━━━━━━━━━━━━━━━━━━

📊 *TEK HİSSE ANALİZ:*
`/analiz PEKGY` — Günlük grafik + analiz
`/analiz4s PEKGY` — 4 saatlik
`/analizh PEKGY` — Haftalık
Ya da direkt yaz: `PEKGY`

🔍 *ÜÇLÜ TARAYICI (Ralli+KAMA+Formasyon+Phase):*
`/tara` — Günlük 626 hisse tara
`/tara4s` — 4 saatlik tara
`/tarah` — Haftalık tara
`/taraoz PEKGY,TEZOL,THYAO` — Seçili hisseler

🎯 *DİP TARAYICI:*
`/dip` — Günlük dip ara
`/dip4s` — 4 saatlik dip ara
`/diph` — Haftalık dip ara

💼 *PORTFÖY:*
`/portfoy` — Portföyüm
`/ekle PEKGY 13.20 100` — Ekle
`/cikar PEKGY` — Çıkar

🔔 *ALARM:*
`/alarm PEKGY 14.20` — Alarm kur
`/alarmlar` — Alarmlarım

━━━━━━━━━━━━━━━━━━━━━━
⚠️ _Yatırım tavsiyesi değildir_
""", parse_mode='Markdown')

async def analiz_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE, interval='1d'):
    if not context.args:
        await update.message.reply_text("❌ Kullanım: `/analiz PEKGY`", parse_mode='Markdown')
        return
    sembol=context.args[0].upper()
    msg=await update.message.reply_text(f"⏳ *{sembol}* analiz ediliyor...", parse_mode='Markdown')
    try:
        r=analiz_uclu(sembol+".IS", interval)
        if not r: raise ValueError("Veri alınamadı")
        buf=grafik_ciz(r)
        caption=f"""📊 *{sembol}.IS — {'Günlük' if interval=='1d' else '4 Saatlik' if interval=='4h' else 'Haftalık'}*
━━━━━━━━━━━━━━━━━━━━━━
💰 Fiyat: `{r['fiyat']:.2f} TL`
📈 Faz: `{r['faz']}`  Skor: `{r['skor']}/12`

🔍 *Sistemler:*
{'✅' if r['ralli_al'] else '❌'} Ralli+KAMA ({r['ralli']} / {r['kama']})
{'✅' if r['form_al'] else '❌'} Formasyon: {r['formasyon']}
{'✅' if r['phase_al'] else '❌'} Phase Risk

📊 *İndikatörler:*
RSI: `{r['rsi']}` {'🔴 Aşırı Alım' if r['rsi']>70 else '🟢 Aşırı Satım' if r['rsi']<30 else '🟡 Nötr'}
ADX: `{r['adx']}`  MFI: `{r['mfi']}`
VAL: `{r['val']:.2f}`

🎯 *Seviyeler:*
⚡ Entry: `{r['fiyat']:.2f}` 🛑 Stop: `{r['sl']:.2f}`
🎯 TP: `{r['tp2']:.2f}`  R/R: `1:{r['rr']}`

⚠️ _Yatırım tavsiyesi değildir_"""
        keyboard=[[
            InlineKeyboardButton("📅 Günlük",callback_data=f"a_1d_{sembol}"),
            InlineKeyboardButton("⏰ 4S",callback_data=f"a_4h_{sembol}"),
            InlineKeyboardButton("📆 Haftalık",callback_data=f"a_1wk_{sembol}")
        ],[
            InlineKeyboardButton("⭐ Favori",callback_data=f"fav_{sembol}"),
            InlineKeyboardButton("🔔 Alarm",callback_data=f"alm_{sembol}")
        ]]
        await msg.delete()
        if buf:
            await update.message.reply_photo(photo=buf,caption=caption,parse_mode='Markdown',reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await update.message.reply_text(caption,parse_mode='Markdown',reply_markup=InlineKeyboardMarkup(keyboard))
    except Exception as e:
        await msg.edit_text(f"❌ {str(e)}")

async def analiz4s_cmd(update,context): await analiz_cmd(update,context,'4h')
async def analizh_cmd(update,context): await analiz_cmd(update,context,'1wk')

# ── Tarama ──
async def _uclu_tara(update, hisseler, baslik, interval="1d"):
    msg=await update.message.reply_text(f"⏳ *{baslik}* başladı...\n{len(hisseler)} hisse taranıyor",parse_mode='Markdown')
    altin=[]; iki_al=[]; phase_only=[]
    for i,sembol in enumerate(hisseler):
        try:
            await msg.edit_text(f"⏳ *{baslik}*\n`{i+1}/{len(hisseler)}` — {sembol}",parse_mode='Markdown')
        except: pass
        r=analiz_uclu(sembol+".IS",interval)
        if r:
            if r["al_sayisi"]==3: altin.append(r)
            elif r["al_sayisi"]==2: iki_al.append(r)
            elif r["phase_al"]: phase_only.append(r)

    altin.sort(key=lambda x:(x["skor"],x["adx"]),reverse=True)
    iki_al.sort(key=lambda x:(x["skor"],x["adx"]),reverse=True)
    phase_only.sort(key=lambda x:x["skor"],reverse=True)
    tf={"1d":"Günlük","4h":"4 Saatlik","1wk":"Haftalık"}.get(interval,"")
    now=datetime.now(TURKEY_TZ).strftime("%d.%m.%Y %H:%M")

    # Altın liste
    metin=f"🏆 *ALTIN LİSTE — 3 SİSTEM AL*\n{tf} | {now}\n━━━━━━━━━━━━━━━━\n"
    if altin:
        for r in altin[:10]:
            metin+=f"\n🥇 *{r['sembol']}* `{r['fiyat']:.2f}TL` Skor:`{r['skor']}/12`\n"
            metin+=f"  Faz:`{r['faz']}` RSI:`{r['rsi']}` ADX:`{r['adx']}`\n"
            metin+=f"  {r['formasyon']} | VAL:`{r['val']}`\n"
            metin+=f"  🛑`{r['sl']}` 🎯`{r['tp2']}` R/R:`1:{r['rr']}`\n"
    else:
        metin+="Bu periyotta bulunamadı.\n"

    metin+=f"\n⭐ *2 SİSTEM AL* ({len(iki_al)} hisse)\n━━━━━━━━━\n"
    for r in iki_al[:8]:
        sistemler=[]
        if r["ralli_al"]: sistemler.append("R+K")
        if r["form_al"]: sistemler.append("Form")
        if r["phase_al"]: sistemler.append("Phase")
        metin+=f"  *{r['sembol']}* `{r['fiyat']:.2f}` {'|'.join(sistemler)} Skor:`{r['skor']}`\n"

    metin+=f"\n📊 *SADECE PHASE RISK* ({len(phase_only)} hisse)\n━━━━━━━━━\n"
    for r in phase_only[:5]:
        metin+=f"  *{r['sembol']}* `{r['fiyat']:.2f}` Faz:`{r['faz']}` RSI:`{r['rsi']}`\n"

    metin+=f"\n━━━━━━━━━━━━━━━━\n⚠️ _Yatırım tavsiyesi değildir_"
    await msg.edit_text(metin,parse_mode='Markdown')

    # Altın liste grafikleri gönder
    for r in altin[:3]:
        buf=grafik_ciz(r)
        if buf:
            await update.message.reply_photo(photo=buf,caption=f"🏆 *{r['sembol']}.IS* — Altın Liste",parse_mode='Markdown')

async def tara_cmd(update,context): await _uclu_tara(update,SEMBOLLER,"ÜÇLÜ TARAMA","1d")
async def tara4s_cmd(update,context): await _uclu_tara(update,SEMBOLLER,"ÜÇLÜ TARAMA 4S","4h")
async def tarah_cmd(update,context): await _uclu_tara(update,SEMBOLLER,"ÜÇLÜ TARAMA HAFTALIK","1wk")

async def taraoz_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Kullanım: `/taraoz PEKGY,TEZOL,THYAO`",parse_mode='Markdown')
        return
    raw=' '.join(context.args)
    hisseler=[h.strip().upper() for h in raw.replace(',',' ').split() if h.strip()]
    await _uclu_tara(update,hisseler,f"ÖZEL TARAMA ({len(hisseler)} hisse)","1d")

# ── Dip Tarama ──
async def _dip_tara(update, hisseler, baslik, interval="1d"):
    msg=await update.message.reply_text(f"⏳ *{baslik}* başladı...\n{len(hisseler)} hisse",parse_mode='Markdown')
    dipler=[]
    for i,sembol in enumerate(hisseler):
        try:
            await msg.edit_text(f"⏳ *{baslik}*\n`{i+1}/{len(hisseler)}` — {sembol}",parse_mode='Markdown')
        except: pass
        r=dip_tarama(sembol+".IS",interval)
        if r: dipler.append(r)

    dipler.sort(key=lambda x:x["dip_skor"],reverse=True)
    tf={"1d":"Günlük","4h":"4 Saatlik","1wk":"Haftalık"}.get(interval,"")
    now=datetime.now(TURKEY_TZ).strftime("%d.%m.%Y %H:%M")

    metin=f"🎯 *DİP TARAMA SONUÇLARI*\n{tf} | {now} | {len(dipler)} hisse\n━━━━━━━━━━━━━━━━\n"
    if dipler:
        for r in dipler[:15]:
            metin+=f"\n🎯 *{r['sembol']}* `{r['fiyat']:.2f}TL` Skor:`{r['dip_skor']}`\n"
            metin+=f"  RSI:`{r['rsi']}` Stoch:`{r['stoch_k']:.0f}` ADX:`{r['adx']}`\n"
            metin+=f"  52H+`%{r['dist_52']:.0f}` VAL:`{r['val']}`\n"
            metin+=f"  " + " ".join(r['sinyaller'][:3])+"\n"
            metin+=f"  🛑`{r['sl']}` 🎯`{r['tp2']}` R/R:`1:{r['rr']}`\n"
    else:
        metin+="Dip sinyali bulunamadı.\n"

    metin+="\n━━━━━━━━━━━━━━━━\n⚠️ _Yatırım tavsiyesi değildir_"
    await msg.edit_text(metin,parse_mode='Markdown')

    # İlk 3'ün grafiğini gönder
    for r in dipler[:3]:
        buf=grafik_ciz(r)
        if buf:
            await update.message.reply_photo(photo=buf,caption=f"🎯 *{r['sembol']}.IS* — Dip Sinyali | Skor: {r['dip_skor']}",parse_mode='Markdown')

async def dip_cmd(update,context): await _dip_tara(update,SEMBOLLER,"DİP TARAMA","1d")
async def dip4s_cmd(update,context): await _dip_tara(update,SEMBOLLER,"DİP TARAMA 4S","4h")
async def diph_cmd(update,context): await _dip_tara(update,SEMBOLLER,"DİP TARAMA HAFTALIK","1wk")

# ── Portföy ──
async def portfoy_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid=str(update.effective_user.id)
    port=context.bot_data.get('port',{}).get(uid,[])
    if not port:
        await update.message.reply_text("💼 Portföy boş.\n`/ekle PEKGY 13.20 100`",parse_mode='Markdown'); return
    msg=await update.message.reply_text("⏳ Güncelleniyor...",parse_mode='Markdown')
    metin="💼 *PORTFÖYÜM*\n━━━━━━━━━━\n"; tm=td=0
    for p in port:
        try:
            df,_=veri_cek_basit(p['sembol'])
            g=float(df['Close'].iloc[-1]); m=p['alis']*p['lot']; d=g*p['lot']
            kz=d-m; kzp=(kz/m)*100; tm+=m; td+=d
            metin+=f"\n{'🟢' if kz>=0 else '🔴'} *{p['sembol']}*\n  {p['alis']:.2f}→`{g:.2f}` {p['lot']}lot `{kz:+.0f}₺`(`{kzp:+.1f}%`)\n"
        except: metin+=f"\n❌ {p['sembol']}\n"
    tkz=td-tm
    metin+=f"\n━━━━━━━━━━\n💰`{tm:,.0f}₺` → `{td:,.0f}₺`\n{'🟢' if tkz>=0 else '🔴'} `{tkz:+,.0f}₺` (`{tkz/tm*100:+.1f}%`)"
    await msg.edit_text(metin,parse_mode='Markdown')

def veri_cek_basit(sembol):
    now=datetime.now(TURKEY_TZ)
    start=(now-timedelta(days=10)).strftime("%Y-%m-%d")
    end=(now+timedelta(days=1)).strftime("%Y-%m-%d")
    df=indir(sembol+".IS",start,end,"1d")
    if df is None: raise ValueError("Veri alınamadı")
    return df, None

async def ekle_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args)<3:
        await update.message.reply_text("❌ `/ekle PEKGY 13.20 100`",parse_mode='Markdown'); return
    sembol=context.args[0].upper()
    try: alis=float(context.args[1].replace(',','.')); lot=int(context.args[2])
    except: await update.message.reply_text("❌ Geçersiz değer"); return
    uid=str(update.effective_user.id)
    if 'port' not in context.bot_data: context.bot_data['port']={}
    if uid not in context.bot_data['port']: context.bot_data['port'][uid]=[]
    ex=next((p for p in context.bot_data['port'][uid] if p['sembol']==sembol),None)
    if ex: ex['alis']=alis; ex['lot']=lot
    else: context.bot_data['port'][uid].append({'sembol':sembol,'alis':alis,'lot':lot})
    await update.message.reply_text(f"✅ *{sembol}* eklendi: `{alis:.2f}TL` × {lot}lot = `{alis*lot:,.0f}₺`",parse_mode='Markdown')

async def cikar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args: await update.message.reply_text("❌ `/cikar PEKGY`",parse_mode='Markdown'); return
    sembol=context.args[0].upper(); uid=str(update.effective_user.id)
    port=context.bot_data.get('port',{}).get(uid,[])
    context.bot_data['port'][uid]=[p for p in port if p['sembol']!=sembol]
    await update.message.reply_text(f"✅ *{sembol}* çıkarıldı.",parse_mode='Markdown')

# ── Alarm ──
async def alarm_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args)<2:
        await update.message.reply_text("❌ `/alarm PEKGY 14.20`",parse_mode='Markdown'); return
    sembol=context.args[0].upper()
    try: hedef=float(context.args[1].replace(',','.'))
    except: await update.message.reply_text("❌ Geçersiz fiyat"); return
    uid=str(update.effective_user.id)
    if 'alarmlar' not in context.bot_data: context.bot_data['alarmlar']={}
    if uid not in context.bot_data['alarmlar']: context.bot_data['alarmlar'][uid]=[]
    context.bot_data['alarmlar'][uid].append({'sembol':sembol,'hedef':hedef,'aktif':True,'tarih':datetime.now(TURKEY_TZ).strftime('%d.%m.%Y')})
    await update.message.reply_text(f"🔔 *Alarm kuruldu!*\n{sembol}.IS → `{hedef:.2f} TL`",parse_mode='Markdown')

async def alarmlar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid=str(update.effective_user.id)
    al=context.bot_data.get('alarmlar',{}).get(uid,[])
    if not al: await update.message.reply_text("Alarm yok. `/alarm PEKGY 14.20`",parse_mode='Markdown'); return
    metin="🔔 *ALARMLARIM*\n━━━━━━━━━━\n"
    for i,a in enumerate(al):
        metin+=f"\n{i+1}. *{a['sembol']}* → `{a['hedef']:.2f}TL` {'🟢Aktif' if a['aktif'] else '🟡Tetiklendi'}\n"
    await update.message.reply_text(metin,parse_mode='Markdown')

async def alarm_kontrol_job(context: ContextTypes.DEFAULT_TYPE):
    for uid,alarmlar in context.bot_data.get('alarmlar',{}).items():
        for a in alarmlar:
            if not a.get('aktif'): continue
            try:
                df,_=veri_cek_basit(a['sembol'])
                g=float(df['Close'].iloc[-1])
                if g>=a['hedef']:
                    a['aktif']=False
                    await context.bot.send_message(chat_id=int(uid),
                        text=f"🔔 *ALARM!*\n*{a['sembol']}.IS* → `{a['hedef']:.2f}TL` hedefine ulaştı!\nGüncel: `{g:.2f}TL`\n\n`/analiz {a['sembol']}`",
                        parse_mode='Markdown')
            except: pass

# ── Otomatik sabah taraması ──
async def sabah_tarama(context: ContextTypes.DEFAULT_TYPE):
    # Chat ID'yi bot_data'dan al
    chat_id=context.bot_data.get('admin_chat_id')
    if not chat_id: return
    await context.bot.send_message(chat_id=chat_id,text="🌅 *Sabah Taraması Başlıyor...*\n626 hisse taranıyor",parse_mode='Markdown')
    sonuclar_altin=[]; sonuclar_dip=[]
    for sembol in SEMBOLLER[:50]:  # İlk 50 hisse (hız için)
        r=analiz_uclu(sembol+".IS","1d")
        if r and r["al_sayisi"]>=2: sonuclar_altin.append(r)
        d=dip_tarama(sembol+".IS","1d")
        if d: sonuclar_dip.append(d)

    metin=f"🌅 *SABAH TARAMASI* {datetime.now(TURKEY_TZ).strftime('%d.%m.%Y')}\n━━━━━━━━━━\n"
    metin+=f"🏆 Altın Liste: {len([r for r in sonuclar_altin if r['al_sayisi']==3])}\n"
    metin+=f"⭐ 2 Sistem AL: {len([r for r in sonuclar_altin if r['al_sayisi']==2])}\n"
    metin+=f"🎯 Dip Sinyali: {len(sonuclar_dip)}\n\n"
    metin+="Tüm tarama için:\n`/tara` `/dip`"
    await context.bot.send_message(chat_id=chat_id,text=metin,parse_mode='Markdown')

# ── Callback ──
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer(); data=q.data
    if data.startswith('a_'):
        parts=data.split('_'); interval=parts[1]; sembol=parts[2]
        context.args=[sembol]
        await analiz_cmd(update,context,interval)
    elif data.startswith('fav_'):
        sembol=data.split('_')[1]; uid=str(q.from_user.id)
        if 'favs' not in context.bot_data: context.bot_data['favs']={}
        if uid not in context.bot_data['favs']: context.bot_data['favs'][uid]=[]
        if sembol not in context.bot_data['favs'][uid]:
            context.bot_data['favs'][uid].append(sembol)
            await q.message.reply_text(f"⭐ *{sembol}* favorilere eklendi!",parse_mode='Markdown')
    elif data.startswith('alm_'):
        sembol=data.split('_')[1]
        await q.message.reply_text(f"🔔 `/alarm {sembol} HEDEF_FİYAT`\nÖrnek: `/alarm {sembol} 15.00`",parse_mode='Markdown')

# ── Direkt hisse yazınca ──
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text=update.message.text.strip().upper()
    if 2<=len(text)<=6 and text.isalpha():
        # Admin chat id kaydet
        context.bot_data['admin_chat_id']=update.effective_chat.id
        context.args=[text]
        await analiz_cmd(update,context,'1d')

async def set_chat_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.bot_data['admin_chat_id']=update.effective_chat.id
    await update.message.reply_text(f"✅ Chat ID kaydedildi: `{update.effective_chat.id}`\nSabah otomatik tarama aktif.",parse_mode='Markdown')

# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════

def main():
    app=Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("help",start))
    app.add_handler(CommandHandler("analiz",analiz_cmd))
    app.add_handler(CommandHandler("analiz4s",analiz4s_cmd))
    app.add_handler(CommandHandler("analizh",analizh_cmd))
    app.add_handler(CommandHandler("tara",tara_cmd))
    app.add_handler(CommandHandler("tara4s",tara4s_cmd))
    app.add_handler(CommandHandler("tarah",tarah_cmd))
    app.add_handler(CommandHandler("taraoz",taraoz_cmd))
    app.add_handler(CommandHandler("dip",dip_cmd))
    app.add_handler(CommandHandler("dip4s",dip4s_cmd))
    app.add_handler(CommandHandler("diph",diph_cmd))
    app.add_handler(CommandHandler("portfoy",portfoy_cmd))
    app.add_handler(CommandHandler("ekle",ekle_cmd))
    app.add_handler(CommandHandler("cikar",cikar_cmd))
    app.add_handler(CommandHandler("alarm",alarm_cmd))
    app.add_handler(CommandHandler("alarmlar",alarmlar_cmd))
    app.add_handler(CommandHandler("kaydet",set_chat_id))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,text_handler))

    # Alarm kontrolü her 5 dakika
    app.job_queue.run_repeating(alarm_kontrol_job,interval=300,first=60)
    # Sabah taraması 08:30
    app.job_queue.run_daily(sabah_tarama,time=pytz.timezone("Europe/Istanbul").localize(datetime.now().replace(hour=8,minute=30,second=0)).timetz())

    print("🚀 BIST Analiz Bot başlatıldı!")
    print("Komutlar: /tara /dip /analiz PEKGY")
    app.run_polling(drop_pending_updates=True)

if __name__=='__main__':
    main()
