import os
from pinecone import Pinecone
from openai import OpenAI
from dotenv import load_dotenv


load_dotenv() # السطر ده بيقرا ملف الـ .env أوتوماتيك
# 1. إعداد مفاتيح الـ API (استبدلها بمفاتيحك الحقيقية)

PINECONE_KEY = os.getenv("PINECONE_API_KEY")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
INDEX_NAME = "n8ntest" # الاسم اللي أنت عملته في موقع بينكون

pc = Pinecone(api_key=PINECONE_KEY)
ai = OpenAI(api_key=OPENAI_KEY)
index = pc.Index(INDEX_NAME)

# 2. دالة تقطيع الملف النصي بأيدينا (كل 100 كلمة حتة)
def split_text_file(file_path, chunk_size=100):
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i:i + chunk_size]))
    return chunks

# 🎯 3. اكتب هنا اسم الفولدر اللي مع الكود بالظبط
FOLDER_PATH = "RAG" 

all_vectors = []
vector_id_counter = 0

print(f"⏳ جاري قراءة الفولدر المجاور: {FOLDER_PATH}...")

# 🔄 اللوب بيلف على الملفات جوه الفولدر
for file_name in os.listdir(FOLDER_PATH):
    if file_name.endswith('.txt'):
        
        # os.path.join هنا بتدمج اسم الفولدر مع اسم الملف أوتوماتيك
        # فبتطلع كدة مثلاً: all_manuals/oil_pump.txt
        file_path = os.path.join(FOLDER_PATH, file_name)
        print(f"\n📄 جاري معالجة ملف: {file_name}")
        
        my_chunks = split_text_file(file_path, chunk_size=100)
        print(f"✅ تم التقطيع إلى {len(my_chunks)} قطعة.")
        
        response = ai.embeddings.create(
            input=my_chunks,
            model="text-embedding-3-small"
        )
        
        for i, item in enumerate(response.data):
            all_vectors.append({
                "id": f"chunk_{vector_id_counter}", 
                "values": item.embedding,
                "metadata": {
                    "text": my_chunks[i],
                    "source_file": file_name 
                }
            })
            vector_id_counter += 1

# 4. الرفع النهائي لـ Pinecone
if all_vectors:
    print(f"\n🚀 جاري رفع {len(all_vectors)} قطعة إلى Pinecone...")
    index.upsert(vectors=all_vectors)
    print("🎉 مبروك! اللوب خلصت وكل الملفات بقت في السحاب!")
else:
    print(f"❌ مفيش أي ملفات .txt جوه فولدر {FOLDER_PATH}!")