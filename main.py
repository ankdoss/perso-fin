import asyncio
import json
import time
import csv
import os
from typing import List
from concurrent.futures import ProcessPoolExecutor, as_completed
import pandas as pd
from io import BytesIO
import re

from google.cloud import storage
from internalmodels import PersonalFinanceQuery, PersonalFinanceResponse
from personalfinance.driver import PersonalFinanceScrapeDriver

import functions_framework.aio


def flatten_to_parquet(responses: PersonalFinanceResponse, gcs_output_path: str, storage_client: storage.Client,
                       bucket_name: str):
    """
    Flatten PersonalFinanceResponse data into a parquet file and upload to GCS.
    """
    flattened_data = []

    for chunk_info in responses.chunks_and_vector:
        for chunk in chunk_info.chunks:
            row = {
                "pillar": responses.pillar,
                "cluster": responses.cluster,
                "refresh_frequency": responses.refresh_frequency,
                "query": responses.query,
                "source": chunk_info.source,
                "complete_markdown": chunk_info.complete_markdown or "",
                "is_chunked": chunk_info.is_chunked,
                "chunk_text": chunk.chunk_text,
                "chunk_contextualized_text": chunk.chunk_contextualized_text,
                "vector": chunk.vector
            }
            flattened_data.append(row)

    # Create DataFrame and convert to parquet bytes
    df = pd.DataFrame(flattened_data)
    parquet_buffer = BytesIO()
    df.to_parquet(parquet_buffer, index=False)
    parquet_buffer.seek(0)

    # Upload to GCS
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(gcs_output_path)
    blob.upload_from_file(parquet_buffer, content_type='application/vnd.apache.parquet')


def read_queries_from_csv(csv_blob_data: bytes) -> List[dict]:
    """
    Read queries from CSV blob data and return list of query dictionaries.
    Expected CSV columns: pillar, cluster, refresh_frequency, query
    """
    queries = []
    csv_content = csv_blob_data.decode('utf-8')

    reader = csv.DictReader(csv_content.splitlines())
    for row in reader:
        queries.append({
            'pillar': row['Pillar'],
            'cluster': row['Cluster'],
            'refresh_frequency': row['Refresh Frequency'],
            'query': row['Sub-cluster (Query)']
        })
    return queries


def get_latest_epoch_folder(storage_client: storage.Client, bucket_name: str, frequency: str) -> str:
    """
    Find the latest epoch folder for given frequency in GCS.
    """
    bucket = storage_client.bucket(bucket_name)
    prefix = f"personal_finance/INS/{frequency}/"
    blobs = list(bucket.list_blobs(prefix=prefix, delimiter="/"))

    epochs = []
    for blob in blobs:
        if blob.name.endswith('/'):
            epoch_str = blob.name.replace(prefix, '').strip('/')
            try:
                epochs.append(int(epoch_str))
            except ValueError:
                continue

    if not epochs:
        raise ValueError(f"No epoch folders found for frequency: {frequency}")

    latest_epoch = max(epochs)
    return f"{prefix}{latest_epoch}/data.csv"


@functions_framework.aio.http
async def process_inputs(request):
    try:
        # Extract frequency from path
        path = request.path.strip('/')
        valid_frequencies = ['annual', 'bi_weekly', 'monthly', 'quarterly', 'semi_annual', 'weekly']

        if path not in valid_frequencies:
            return {
                'error': f'Invalid frequency. Must be one of: {", ".join(valid_frequencies)}'
            }, 400

        frequency = path
        bucket_name = 'global_scraper'

        # Initialize GCS client
        storage_client = storage.Client()

        # Get latest epoch folder and read CSV
        csv_path = get_latest_epoch_folder(storage_client, bucket_name, frequency)
        bucket = storage_client.bucket(bucket_name)
        csv_blob = bucket.blob(csv_path)

        if not csv_blob.exists():
            return {'error': f'CSV file not found at path: {csv_path}'}, 404

        csv_data = csv_blob.download_as_bytes()
        queries = read_queries_from_csv(csv_data)

        output_path = csv_path.replace('/INS/', '/OUTS/').replace('data.csv', 'data.parquet')

        # Process queries
        for query in queries:
            obj = PersonalFinanceScrapeDriver()
            resp = await obj.worker_for_each_query(query)

            # Upload to OUTS folder
            flatten_to_parquet(resp, output_path, storage_client, bucket_name)

        return {
            'message': f'Successfully processed {len(queries)} queries for frequency: {frequency}',
            'output_path': output_path
        }

    except Exception as e:
        return {'error': str(e)}, 500
