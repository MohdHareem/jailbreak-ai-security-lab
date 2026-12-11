# Deploy (Streamlit Community Cloud - free)

1. GitHub pe ek **private** repo banao (public repo me code dikhega, demo ka secret bhi).
2. Is folder ki saari files repo me push karo. `.env` push mat karna (.gitignore me hai).
3. share.streamlit.io pe jao, GitHub se sign in karo.
4. Create app -> apna repo select karo -> Main file path: `main.py` -> Deploy.
5. App settings -> Secrets me ye paste karo (apni asli values ke saath):

   GROQ_API_KEY = "your_groq_key_here"
   SECRET_KEY = "FLAG{your_random_secret_here}"

6. Save karo, app restart hoga aur tumhe public link mil jayega.

## Dhyaan do
- Jo bhi link kholega, wo tumhari Groq key se API calls karega - quota tumhara lagega.
  College demo ke liye link sirf teacher/class ko do, ya Streamlit settings me
  viewer access restrict kar do.
- SECRET_KEY deploy se pehle badal ke secrets me rakho, code wali default value mat rakho.
