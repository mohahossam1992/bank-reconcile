import io
import pandas as pd
import streamlit as st
from core import reconcile

st.set_page_config(page_title='Bank Reconcile', layout='wide')
ar = st.sidebar.selectbox('Language / اللغة', ['English', 'العربية']) == 'العربية'
def label(en, arabic): return arabic if ar else en
st.title(label('Bank Reconcile', 'مطابقة البنك'))
st.write(label('Compare bank and ledger files. Review every proposed match before posting.', 'قارن كشف البنك بدفتر الأستاذ وراجع كل مطابقة قبل التسجيل.'))
st.info(label('Columns: id, date (YYYY-MM-DD), amount, reference (optional). Same currency; receipts positive, payments negative in BOTH files.', 'الأعمدة: id وdate بصيغة YYYY-MM-DD وamount وreference اختياري. نفس العملة؛ المقبوضات موجبة والمدفوعات سالبة في الملفين.'))
st.caption(label('Files stay in this running Python process; this app does not upload them to an external API. Hosting administrators may still access hosted data. Use local deployment for confidential records.', 'تُعالج الملفات داخل عملية البرنامج دون إرسالها إلى API خارجي. قد يتمكن مسؤول الاستضافة من الوصول لبيانات الخادم؛ شغّل البرنامج محليًا للمستندات السرية.'))
bank = st.file_uploader(label('Bank file', 'كشف البنك'), type=['csv','xlsx'])
ledger = st.file_uploader(label('Ledger file', 'دفتر الأستاذ'), type=['csv','xlsx'])
days = st.number_input(label('Date tolerance (days)', 'سماح فرق التاريخ بالأيام'), min_value=0, max_value=30, value=3)
def read(upload):
    data = upload.getvalue()
    frame = pd.read_csv(io.BytesIO(data), dtype=str, keep_default_na=False) if upload.name.lower().endswith('.csv') else pd.read_excel(io.BytesIO(data), dtype=str, keep_default_na=False)
    frame.columns = [str(c).strip().lower() for c in frame.columns]
    if not {'id','date','amount'}.issubset(frame.columns): raise ValueError('Required columns: id, date, amount')
    return frame.to_dict('records')
if st.button(label('Reconcile', 'بدء المطابقة')) and bank and ledger:
    try:
        result = pd.DataFrame(reconcile(read(bank), read(ledger), int(days)))
        st.dataframe(result, use_container_width=True)
        st.download_button(label('Download review CSV', 'تنزيل نتيجة المراجعة'), result.to_csv(index=False).encode('utf-8-sig'), 'reconciliation.csv', 'text/csv')
    except (ValueError, OSError, ImportError) as exc:
        st.error(str(exc))
