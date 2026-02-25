import asyncio
from api.code_base.func_download_twelve_data import db_download_twelve_data as download_twelve
from datetime import datetime as dt, timedelta
from django.core.management.base import BaseCommand

MODELS_MAP = [
        'StocksList',
        'ForexPairsList',
        'CommoditiesList',
        'CryptocurrenciesList',
        'FundsList',
        'MutualfundsList',
        'BondsList',
        'ETFsList',
        'ETFsListShort'
        ]

class Command(BaseCommand):
    help = 'Download all Assetlists'

    def handle(self, *args, **kwargs):
        self.start()

    def start(self):
        print('run download lists')
        now_all = dt.now()
        now_download = timedelta(0)
        for model_name in MODELS_MAP:
            #print(f'update {model_name}')
            now_model = dt.now()
            #try:
            retry, download_time = download_twelve(model_name, 'upsert_fast_chunks')
            now_download += download_time
            #except Exception as e:
            #    print(f'ERROR: {e}')
            #    break
            print(f'finish {model_name} in {dt.now()-now_model}')

        full_time = dt.now()-now_all
        full_time_without_download = full_time - now_download

        print(f'Full time: {full_time}')
        print(f'time without download: {full_time_without_download}')
        print('all done :)')