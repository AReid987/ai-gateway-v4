---
type: Page
title: Groq Model Limits
description: null
icon: null
createdAt: '2026-01-20T05:40:00.998Z'
creationDate: 2026-01-19 23:40
modificationDate: 2026-01-19 23:41
tags: []
coverImage: null
---

Based on latest documentation (Jan 2026):

## General Limits
- **Requests Per Minute (RPM):** 30
- **Requests Per Day (RPD):** 14,400
- **Tokens Per Minute (TPM):** 40,000

### Current Limits

| Model                                         | Requests per Minute | Requests per Day | Tokens per Minute      | Tokens per Day        |
| :-------------------------------------------- | :------------------ | :--------------- | :--------------------- | :-------------------- |
| allam-2-7b                                    | 30                  | 7K               | 6K                     | 500K                  |
| groq/compound                                 | 30                  | 250              | 70K                    | No limit              |
| groq/compound-mini                            | 30                  | 250              | 70K                    | No limit              |
| llama-3.1-8b-instant                          | 30                  | 14.4K            | 6K                     | 500K                  |
| llama-3.3-70b-versatile                       | 30                  | 1K               | 12K                    | 100K                  |
| meta-llama/llama-4-maverick-17b-128e-instruct | 30                  | 1K               | 6K                     | 500K                  |
| meta-llama/llama-4-scout-17b-16e-instruct     | 30                  | 1K               | 30K                    | 500K                  |
| meta-llama/llama-guard-4-12b                  | 30                  | 14.4K            | 15K                    | 500K                  |
| meta-llama/llama-prompt-guard-2-22m           | 30                  | 14.4K            | 15K                    | 500K                  |
| meta-llama/llama-prompt-guard-2-86m           | 30                  | 14.4K            | 15K                    | 500K                  |
| moonshotai/kimi-k2-instruct                   | 60                  | 1K               | 10K                    | 300K                  |
| moonshotai/kimi-k2-instruct-0905              | 60                  | 1K               | 10K                    | 300K                  |
| openai/gpt-oss-120b                           | 30                  | 1K               | 8K                     | 200K                  |
| openai/gpt-oss-20b                            | 30                  | 1K               | 8K                     | 200K                  |
| openai/gpt-oss-safeguard-20b                  | 30                  | 1K               | 8K                     | 200K                  |
| qwen/qwen3-32b                                | 60                  | 1K               | 6K                     | 500K                  |
| Speech to Text                                |                     |                  |                        |                       |
| Model                                         | Requests per Minute | Requests per Day | Audio Seconds per Hour | Audio Seconds per Day |
| whisper-large-v3                              | 20                  | 2K               | 7.2K                   | 28.8K                 |
| whisper-large-v3-turbo                        | 20                  | 2K               | 7.2K                   | 28.8K                 |
| Text to Speech                                |                     |                  |                        |                       |
| Model                                         | Requests per Minute | Requests per Day | Tokens per Minute      | Tokens per Day        |
| canopylabs/orpheus-arabic-saudi               | 10                  | 100              | 1.2K                   | 3.6K                  |
| canopylabs/orpheus-v1-english                 | 10                  | 100              | 1.2K                   | 3.6K                  |
