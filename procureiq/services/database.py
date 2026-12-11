import os
from .analytics import pipeline, validate

def connect(uri):
    from pymongo import MongoClient
    client=MongoClient(uri,serverSelectionTimeoutMS=5000,connectTimeoutMS=5000,appname='ProcureIQ',tls=True)
    client.admin.command('ping')
    return client

def get_collection(client):
    return client['procureiq_lite']['contract_awards']

def run_live(client,query):
    result=next(get_collection(client).aggregate(pipeline(query),maxTimeMS=30000))
    return validate(result)

def live_options(client):
    c=get_collection(client)
    return {k:sorted(v for v in c.distinct(f,{'in_analysis_scope':True}) if isinstance(v,str)) for k,f in [('market','borrower_country'),('region','region'),('method','procurement_method')]}
