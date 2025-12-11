"""
パラメータファイル
"""
import logging
from logging.handlers import TimedRotatingFileHandler
import os

FILENAME_DICT={ #lot名が入るところは%LOT%を入れる
    "DC1":"%LOT%_ID1.TXT",
    "AC1":"*_%LOT%.csv",
    "AC2":"*_%LOT%.csv",
    "DC2":"%LOT%_ID4.TXT",
    "SURF":"%LOT%/result1_%LOT%_Vision1.csv",
    "BACK":"%LOT%/result1_%LOT%_Vision2.csv",
    "SURF2":"/result1_%LOT%_Vision1.csv", #外観フォルダ分割対策用
    "BACK2":"/result1_%LOT%_Vision2.csv", #外観フォルダ分割対策用
}

MACHINE="CH-08" #装置名
#Ver1.7.0->DCフォーマット変更対応
#Ver1.7.1->旧DCデータが来た際のチェックを追加
VERSION="1.7.1" #ソフトバージョン
FONT_TYPE="meiryo"
PASSWORD="1234"
DEBUG=False
TRAYDATACOPY=False

#LOGGINGの設定
#ログ出力先を変える場合はここに絶対パスかmain_ui.pyからの相対パスを書いてください
LOG_DIR = 'LOG'

# ロガーの設定
def setup_logger():
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)

    logger = logging.getLogger('DailyLogger')
    logger.setLevel(logging.INFO)
    
    # ログファイルのパス
    log_filename = os.path.join(LOG_DIR, 'log.txt')
    
    # 日毎にログファイルをローテーション
    handler = TimedRotatingFileHandler(log_filename, when='midnight', interval=1, backupCount=30)
    handler.suffix = "%Y-%m-%d"
    handler.setLevel(logging.INFO)
    
    # ログフォーマットの設定
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger

logger = setup_logger()

#ロット分割時の外観検査resultの挙動
#FILEは一つのファイルに結果が出力される、FOLDERは複数フォルダ_00,_01等に結果が出力される
#INSP_TYPE="FILE"
INSP_TYPE="FOLDER"
#INSP_TYPE="SKIP"
