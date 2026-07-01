# Tool Schema

## ingest_file

Input: `file_path`, `collection`, `force_reindex`.
Output: status, doc_id, file_name, collection, chunk_count, message.

## ingest_folder

Input: `folder_path`, `collection`, `recursive`, `file_types`.
Output: file_count, success_count, failed_count, failed_files.

## search_knowledge

Input: `query`, `collection`, `top_k`, `search_mode`, `use_rerank`.
Output: chunk_id, doc_id, file_name, section, page, score, text.

## read_chunk_neighbors

Input: `chunk_id`, `window_size`.
Output: center_chunk_id, neighbors.

## summarize_document

Input: `doc_id`, `section`, `summary_type`.
Output: summary and basis_chunk_ids.

## query_table

Input: `doc_id`, `query`.
Output: matched_tables.

## verify_citation

Input: `answer`, `citations`.
Output: supported, confidence, evidence, unsupported_claims.

## get_eval_report

Input: `collection`, `report_type`.
Output: metrics, failure_cases, strategy_compare.

## list_documents

Input: `collection`.
Output: documents.

## delete_document

Input: `doc_id`.
Output: status and message.

## server_status

Input: `{}`.
Output: status, document_count, chunk_count, collections, embedding_model, vector_store, flags, started_at.

