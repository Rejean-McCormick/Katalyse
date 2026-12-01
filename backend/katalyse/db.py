"""Transactional metadata; durable revisions and local outbox."""
import os
from sqlalchemy import (create_engine, MetaData, Table, Column, String, Integer, Text, JSON,
                        UniqueConstraint, ForeignKeyConstraint, Index, event)
from sqlalchemy.pool import StaticPool
metadata = MetaData()
heads = Table('aggregate_head', metadata, Column('id',String(36),primary_key=True),
    Column('scope',String(255),nullable=False), Column('workspace_id',String(36),nullable=False),
    Column('kind',String(80),nullable=False), Column('revision',Integer,nullable=False),
    Column('body',JSON,nullable=False), UniqueConstraint('scope','id'))
Index('head_workspace_kind',heads.c.scope,heads.c.workspace_id,heads.c.kind,heads.c.id)
revisions = Table('aggregate_revision', metadata, Column('scope',String(255),primary_key=True),
    Column('id',String(36),primary_key=True), Column('revision',Integer,primary_key=True),
    Column('body',JSON,nullable=False),Column('reason',Text,nullable=False),Column('actor',String(255),nullable=False),
    ForeignKeyConstraint(['scope','id'],['aggregate_head.scope','aggregate_head.id']))
workspaces = Table('workspace',metadata,Column('scope',String(255),primary_key=True),
    Column('project_key',String(255),primary_key=True),Column('id',String(36),nullable=False,unique=True))
idem = Table('idempotency_record',metadata,Column('scope',String(255),primary_key=True),
    Column('actor',String(255),primary_key=True),Column('operation',String(255),primary_key=True),
    Column('key',String(128),primary_key=True),Column('fingerprint',String(64),nullable=False),Column('response',JSON,nullable=False))
outbox=Table('outbox',metadata,Column('event_id',String(36),primary_key=True),Column('scope',String(255),nullable=False),
    Column('workspace_id',String(36),nullable=False),Column('body',JSON,nullable=False),Column('status',String(30),nullable=False,default='pending'))
Index('events_scope_workspace',outbox.c.scope,outbox.c.workspace_id,outbox.c.event_id)
intents=Table('operation_intent',metadata,Column('id',String(36),primary_key=True),Column('scope',String(255),nullable=False),
    Column('workspace_id',String(36),nullable=False),Column('body',JSON,nullable=False),Column('status',String(30),nullable=False))
receipts=Table('owner_receipt',metadata,Column('id',String(36),primary_key=True),Column('scope',String(255),nullable=False),Column('body',JSON,nullable=False))
results=Table('demo_result',metadata,Column('id',String(36),primary_key=True),Column('scope',String(255),nullable=False),Column('workspace_id',String(36),nullable=False),Column('body',JSON,nullable=False))
def make_engine(url=None):
    url=url or os.getenv('KATALYSE_DATABASE_URL','sqlite:///./katalyse-v02.db')
    kwargs={}
    if url.startswith('sqlite'):
        kwargs['connect_args']={'check_same_thread':False}
        if ':memory:' in url: kwargs['poolclass']=StaticPool
    engine=create_engine(url,**kwargs)
    if url.startswith('sqlite'):
        @event.listens_for(engine,'connect')
        def fk(conn, _): conn.execute('PRAGMA foreign_keys=ON')
    metadata.create_all(engine)
    return engine

# Operational workbench tables are separate from the canonical scientific aggregate model.
# Each result is staged, never a committed Kristal artifact or owner receipt.
jobs=Table('workbench_job',metadata,
    Column('id',String(36),primary_key=True),Column('scope',String(255),nullable=False),
    Column('workspace_id',String(36),nullable=False),Column('actor',String(255),nullable=False),
    Column('key',String(128),nullable=False),Column('fingerprint',String(64),nullable=False),
    Column('tool',String(100),nullable=False),Column('state',String(30),nullable=False),
    Column('created_at',String(40),nullable=False),Column('updated_at',String(40),nullable=False),
    Column('lease_until',String(40)),Column('lease_token',String(36)),Column('attempt',Integer,nullable=False),
    Column('input',JSON,nullable=False),Column('subject',JSON),Column('output',JSON),Column('failure',JSON),
    UniqueConstraint('scope','workspace_id','actor','key'))
Index('jobs_scope_workspace',jobs.c.scope,jobs.c.workspace_id,jobs.c.created_at)
corpus_docs=Table('local_corpus_document',metadata,
    Column('id',String(36),primary_key=True),Column('scope',String(255),nullable=False),Column('workspace_id',String(36),nullable=False),
    Column('actor',String(255),nullable=False),Column('digest',String(64),nullable=False),Column('created_at',String(40),nullable=False),
    Column('body',JSON,nullable=False),UniqueConstraint('scope','workspace_id','digest'))
Index('corpus_workspace',corpus_docs.c.scope,corpus_docs.c.workspace_id)
work_notes=Table('workbench_note',metadata,
    Column('id',String(36),primary_key=True),Column('scope',String(255),nullable=False),Column('workspace_id',String(36),nullable=False),
    Column('actor',String(255),nullable=False),Column('studio',String(30),nullable=False),Column('revision',Integer,nullable=False),Column('updated_at',String(40),nullable=False),Column('body',JSON,nullable=False))
work_note_revisions=Table('workbench_note_revision',metadata,Column('id',String(36),primary_key=True),Column('revision',Integer,primary_key=True),Column('scope',String(255),nullable=False),Column('body',JSON,nullable=False))
Index('notes_workspace',work_notes.c.scope,work_notes.c.workspace_id,work_notes.c.studio)
