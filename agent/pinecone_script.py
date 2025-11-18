from pinecone import Pinecone, Index
import json

pc = Pinecone(api_key="pcsk_2Q9fZG_Hqwu16ZsukdGpKq65RQRFEsVuWWNYo3gut1Jub69abY7eaDEX1hDbzTMM4DwM7k")

index_name = "agent-test-2"
index = pc.Index(index_name)
