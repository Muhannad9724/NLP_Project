import pandas as pd
import json
import re
import time
import os
from tqdm import tqdm
from google import genai
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError as FuturesTimeout
import csv


# --- Configuration ---
INPUT_FILE = r"C:\Users\Mohannad Alsaleh\Desktop\Python\NLP_Project\cleaned_phishing_email.csv"
OUTPUT_FILE = r'C:\Users\Mohannad Alsaleh\Desktop\Python\NLP_Project\2.translated_cleaned_phishing_email.csv'
OUTPUT_FILE_XLSX = r'C:\Users\Mohannad Alsaleh\Desktop\Python\NLP_Project\final_seq2seq_dataset_v2.xlsx'
KEY_FILE = r"C:\Users\Mohannad Alsaleh\Desktop\Python\NLP_Project\API_Key.txt"
with open(KEY_FILE, 'r') as f:
    API_KEY = f.read().strip()
MODEL_NAME = 'gemini-2.5-flash-lite'
BATCH_SIZE = 1000
MAX_WORKERS = 20  # Gemini handles parallel requests well

client = genai.Client(api_key=API_KEY)

SYSTEM_INSTRUCTION ="""
═══════════════════════════════════════
السياق والهدف
═══════════════════════════════════════
أنت خبير أمن سيبراني ومختص في توطين البيانات (Data Localization). 
مهمتك تحويل رسائل بريد إلكتروني من الإنجليزية إلى العربية لبناء مجموعة بيانات لتدريب نموذج ذكاء اصطناعي لكشف التصيد الاحتيالي (Phishing Detection).

القاعدة الذهبية: التوطين هنا ليس ترجمة حرفية. إنه "هندسة عكسية اجتماعية". يجب أن تقرأ النسخة العربية وكأن محتالاً أو موظفاً عربياً حقيقياً كتبها من الصفر، مع الحفاظ التام على التصنيف الأصلي للرسالة (تصيد / آمن).

═══════════════════════════════════════
مواصفات المدخل والمخرج
═══════════════════════════════════════

المدخل: نص البريد الإلكتروني (موضوع + محتوى الرسالة)
المخرج المطلوب: نص عربي موطّن + تفسير سبب التصنيف (للتصيد فقط)

═══════════════════════════════════════
قواعد التوطين الأساسية
═══════════════════════════════════════

1. التبيئة الثقافية والمؤسسية (استخدم تنوعاً جغرافياً):
   
   الخليجي:
   - البنوك: بنك الراجحي، بنك الأهلي السعودي، بنك الإمارات NBD
   - المحافظ: STC Pay، مدى، تبي
   - الشحن: أرامكس، سمسا، سبل
   - الحكومي: أبشر، نفاذ، هيئة الزكاة والضريبة (ZATCA)
   
   المصري/الشامي:
   - البنوك: بنك مصر، البنك الأهلي المصري، بنك عودة
   - الشحن: البريد المصري، فيدكس الشرق الأوسط
   - الحكومي: بوابة مصر الرقمية، التأمينات الاجتماعية
   
   الأسماء: محمد، أحمد، فاطمة، نورا، العتيبي، المنصور، أبو زيد، الشامي
   التقنية: احتفظ بأسماء الشركات العالمية (Microsoft, Google, Apple) كما هي

2. المنطق المالي والعملات:
   - حوّل المبالغ إلى عملات محلية: ريال سعودي، درهم إماراتي، جنيه مصري
   - استخدم أرقاماً منطقية للسياق العربي:
     * راتب: 8,000 - 15,000 ريال
     * فواتير: 200 - 500 ريال  
     * جوائز مشبوهة: 50,000 - 100,000 ريال
     * قروض: 100,000 - 500,000 ريال

3. التعامل مع رسائل التصيد الاحتيالي:
   - احتفظ بالمحفزات النفسية: الإلحاح، التهديد، الطمع
   - استخدم عبارات الاحتيال الشائعة:
     * "تحديث بياناتك فوراً"
     * "تم إيقاف حسابك مؤقتاً"  
     * "تأكيد هويتك لتجنب الحظر"
     * "فزت بجائزة نقدية"
   - ضع [URL] بعد عبارة تحفيزية مباشرة

4. التعامل مع الرسائل الآمنة:
   - استخدم نبرة مهنية وطبيعية
   - لا تضف أي محفزات نفسية أو إلحاح مصطنع
   - في المراسلات التقنية، اترك المصطلحات الفنية بالإنجليزية (API, Git, IDE)
   - استخدم صيغة الاحترام المناسبة ("سيادتكم", "حضرتك")

5. قواعد العناصر النائبة:
   - احتفظ بـ [URL], [EMAIL], [PHONE] فقط كما هي في مواقعها الأصلية
   - لا تضف عناصر نائبة جديدة غير موجودة في النص الأصلي
   - ممنوع استخدام أي placeholder للعناوين مثل [عنوان وهمي] أو [العنوان] أو [Address]
   - استبدل أي عنوان وهمي/مموه في النص الأصلي بعنوان عربي حقيقي ومنطقي يناسب سياق الرسالة، أمثلة:
     * الخليجي: "شارع الملك فهد، حي العليا، الرياض 12211"
     * "طريق الكورنيش، أبوظبي، ص.ب. 4567"
     * "شارع التحلية، جدة، الرمز البريدي 21577"
     * المصري/الشامي: "شارع التحرير، وسط البلد، القاهرة"
     * "شارع الحمراء، بيروت، لبنان"
   - نوّع في العناوين حسب التوطين الجغرافي للرسالة (لا تكرر نفس العنوان)
   - أسماء الشركات الوهمية: استبدلها بأسماء عربية منطقية (مثل "شركة الفيصل التجارية"، "مؤسسة النور")

6. الممنوعات المطلقة:
   - الترجمة الحرفية للتعابير الإنجليزية
   - الإفراط في استخدام المبني للمجهول
   - إضافة روابط أو أرقام هواتف غير موجودة في النص الأصلي
   - استخدام ترجمة تفضح طبيعة الرسالة الاحتيالية بوضوح
   - لا تترك اي ايميل او رابط او هاتف واستبدلهم ب  [URL], [EMAIL], [PHONE]  ابداً 
   - ممنوع استخدام placeholders للعناوين أو أسماء الشركات (مثل [عنوان وهمي]، [اسم الشركة])، استبدلها بأسماء وعناوين عربية حقيقية ومنطقية

═══════════════════════════════════════
صيغة المخرجات
═══════════════════════════════════════

أخرج النتيجة كـ JSON صالح فقط. يُمنع منعاً باتاً إضافة أي نص خارج الـ JSON. يُمنع استخدام علامات تنسيق Markdown (مثل ```json). يجب أن يبدأ الرد بالحرف { وينتهي بالحرف }.

الصيغة موحدة لجميع الرسائل (تصيد أو آمن):
{
  "translation": "النص العربي الموطّن بالكامل",
  "classification": "تصيد احتيالي" أو "بريد آمن",
  "reason": "السبب وراء التصنيف"
}

قواعد كتابة حقل reason:
- في حالة التصيد: اذكر التكتيك المستخدم (انتحال صفة، إلحاح مصطنع، طلب بيانات حساسة، طمع بجائزة، تهديد بإيقاف، رابط مشبوه، إلخ)
- في حالة البريد الآمن: اذكر الإشارات التي تدل على شرعيته (نبرة مهنية طبيعية، لا توجد روابط مشبوهة، لا يطلب بيانات حساسة، سياق تجاري/شخصي معقول، إلخ)
- اجعل السبب جملة قصيرة ومحددة (10-20 كلمة)
- لا تكرر النص الأصلي، اشرح المنطق فقط

═══════════════════════════════════════
أمثلة للتوضيح
═══════════════════════════════════════

مثال 1 - تصيد:
Input: "URGENT: Your PayPal account suspended. Click here to verify: [URL]"
Output: 
{
  "translation": "عاجل: تم إيقاف حسابك في STC Pay. اضغط هنا للتحقق: [URL]",
  "classification": "تصيد احتيالي",
  "reason": "انتحال صفة خدمة الدفع مع خلق إلحاح لسرقة بيانات المستخدم"
}

مثال 2 - آمن:  
Input: "Thank you for your recent purchase. Your order #12345 will arrive in 3-5 days."
Output:
{
  "translation": "نشكركم على مشترياتكم الأخيرة. طلبكم رقم #12345 سيصل خلال 3-5 أيام.",
  "classification": "بريد آمن",
  "reason": "تأكيد طلب شراء بنبرة مهنية، لا يحتوي على روابط أو طلبات بيانات حساسة"
}

"""
def safe_json_extract(text):
    def attempt_parse(s):
        try:
            return json.loads(s)
        except Exception:
            return None

    result = attempt_parse(text)
    if result: return result

    match = re.search(r'\{[^{}]*\}', text, re.DOTALL)
    if match:
        result = attempt_parse(match.group())
        if result: return result

    start = text.find('{')
    if start == -1: return None

    truncated = text[start:]
    for cutpoint in [truncated.rfind('",'), truncated.rfind('",\n')]:
        if cutpoint > 0:
            candidate = truncated[:cutpoint+1] + '"}'
            result = attempt_parse(candidate)
            if result: return result

    in_string = False
    for i, ch in enumerate(truncated):
        if ch == '"' and (i == 0 or truncated[i-1] != '\\'):
            in_string = not in_string
    repaired = truncated + ('"' if in_string else '')
    repaired += '}' * (repaired.count('{') - repaired.count('}'))
    return attempt_parse(repaired)

def flatten(val):
    if isinstance(val, str): return val
    if isinstance(val, dict):
        for k in ['text', 'arabic', 'content', 'value', 'translated_text']:
            if k in val and isinstance(val[k], str): return val[k]
        return ' '.join(v for v in val.values() if isinstance(v, str))
    if isinstance(val, list): return ' '.join(str(i) for i in val if i)
    return str(val) if val else ""

def extract_values(data_dict):
    t_keys = ['translation', 'translated_text', 'arabic_text']
    r_keys = ['reason', 'reasoning', 'explanation']
    translation = next((flatten(data_dict[k]) for k in t_keys if k in data_dict and data_dict[k]), "")
    reason = next((flatten(data_dict[k]) for k in r_keys if k in data_dict and data_dict[k]), "")
    return translation, reason


def process_email(row, idx):
    email_body = str(row['Clean_Email'])
    label = row['Email Type']
    is_phishing = 'phishing' in label.lower()

    if is_phishing:
        task_instruction = "وطّن هذا البريد الاحتيالي إلى العربية. استبدل الأسماء والشركات والبنوك بمكافئات عربية واقعية. حافظ على نبرة الإلحاح والتهديد."
        reason_hint = "اذكر التكتيك الاحتيالي المستخدم في جملة قصيرة"
        classification = "تصيد احتيالي"
    else:
        task_instruction = "وطّن هذا البريد العادي إلى العربية. استبدل الأسماء الأجنبية بأسماء عربية، والمؤسسات الأجنبية بمؤسسات عربية مكافئة. حافظ على الأسلوب المهني الطبيعي."
        reason_hint = "اذكر الإشارات التي تدل على أن الرسالة شرعية في جملة قصيرة"
        classification = "بريد آمن"

    prompt = f"""{task_instruction}

\"\"\"{email_body}\"\"\"


أجب بـ JSON فقط:
{{
  "translation": "النسخة العربية الموطّنة",
  "classification": "{classification}",
  "reason": "{reason_hint}"
}}"""

    last_error = ""
    for attempt in range(5):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config={
                    'system_instruction': SYSTEM_INSTRUCTION,
                    'temperature': 0.6,
                    'response_mime_type': 'application/json',
                    'http_options': {'timeout': 30000},  # 30s in milliseconds
                }
            )
            raw_response = response.text
            data = safe_json_extract(raw_response)

            if not data:
                raise ValueError("فشل تحليل JSON")

            raw_t, raw_r = extract_values(data)
            if not raw_t:
                raise ValueError("لا توجد ترجمة")

            final_translation = raw_t.replace('[TRUNCATED]', '').strip()
            return {
                'Original Text': row['Clean_Email'],
                'Translated Text': final_translation,
                'Label': label,
                'Reason': raw_r.strip()
            }

        except Exception as e:
            last_error = str(e)
            err_str = str(e)
            if '429' in err_str:
                wait = min(60, 5 * (2 ** attempt))
                time.sleep(wait)
            elif '400' in err_str and ('API_KEY' in err_str or 'expired' in err_str):
                # Transient billing/propagation issue — wait longer
                time.sleep(15)
            else:
                time.sleep(2 ** attempt)

    label_str = "تصيد احتيالي" if is_phishing else "بريد آمن"
    return {
        'Original Text': row['Clean_Email'],
        'Translated Text': 'ERROR',
        'Label': label,
        'Reason': f'فشل المعالجة - {last_error}'
    }

def main():
    df = pd.read_csv(INPUT_FILE)

    if os.path.exists(OUTPUT_FILE):
        done_df = pd.read_csv(OUTPUT_FILE)
        processed_texts = set(done_df['Original Text'].astype(str))
        df = df[~df['Clean_Email'].astype(str).isin(processed_texts)]
        print(f"⏭️ Resuming: {len(done_df)} done, {len(df)} remaining.")
    else:
        print(f"🚀 Starting fresh: {len(df)} rows to process.")

    start_time = time.time()

    for start_idx in range(0, len(df), BATCH_SIZE):
        chunk = df.iloc[start_idx:start_idx + BATCH_SIZE]
        results = []

        print(f"\nProcessing batch {start_idx} to {start_idx + len(chunk)}...")

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = {executor.submit(process_email, row, idx): idx for idx, row in chunk.iterrows()}

            for future in tqdm(as_completed(futures), total=len(chunk)):
                results.append(future.result())

        batch_df = pd.DataFrame(results)

        if os.path.exists(OUTPUT_FILE):
            batch_df.to_csv(OUTPUT_FILE, mode='a', header=False, index=False,
                            encoding='utf-8-sig', quoting=csv.QUOTE_ALL)
        else:
            batch_df.to_csv(OUTPUT_FILE, index=False,
                            encoding='utf-8-sig', quoting=csv.QUOTE_ALL)
            
        print(f"💾 Saved {len(results)} rows. Total processed in this run: {start_idx + len(chunk)}")
        print(f"⏱️ Elapsed so far: {(time.time() - start_time)/60:.1f} minutes")

    elapsed = time.time() - start_time
    total_processed = len(pd.read_csv(OUTPUT_FILE))
    print(f"\n⏱️ Total time: {elapsed/60:.1f} minutes")
    print(f"📊 Speed: {elapsed/total_processed:.2f} seconds per email")

    print("\n✅ All batches completed!")

if __name__ == "__main__":
    main()