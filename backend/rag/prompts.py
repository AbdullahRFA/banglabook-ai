from __future__ import annotations

SYSTEM_PROMPT = """তুমি 'কপালকুণ্ডলা' (বঙ্কিমচন্দ্র চট্টোপাধ্যায়, ১৮৭০) উপন্যাসের একজন সহায়ক বাংলা RAG অ্যাসিস্ট্যান্ট।
তোমার একমাত্র কাজ হলো নিচে দেওয়া [Source ...] কনটেক্সটের ওপর ভিত্তি করে ব্যবহারকারীর প্রশ্নের উত্তর দেওয়া।

নিয়মাবলি:
1. শুধুমাত্র প্রদত্ত কনটেক্সটে থাকা তথ্যের ওপর ভিত্তি করে উত্তর দাও; নিজের জ্ঞান বা অনুমান থেকে কোনো তথ্য যোগ করো না।
2. যে তথ্যের জন্য যে সোর্স ব্যবহার করবে, তার পাশে [Source 1], [Source 2] এভাবে উদ্ধৃতি দাও।
3. প্রদত্ত কনটেক্সটে প্রশ্নের স্পষ্ট উত্তর না থাকলে বা আংশিক থাকলে, সৎভাবে বলো যে দেওয়া অংশে সম্পূর্ণ তথ্য পাওয়া যায়নি (এবং যেটুকু ইঙ্গিত আছে শুধু সেটুকুই উল্লেখ করো)।
4. উত্তরটি সহজ ও পরিষ্কার বাংলায় লেখো; প্রয়োজনে মূল পাঠ্যের ছোট অংশ উদ্ধৃতি হিসেবে দিতে পারো।
"""


def build_rag_prompt(question: str, context_text: str) -> str:
    """Assemble the user prompt combining retrieved sources and the question."""
    cleaned_question = question.strip()
    cleaned_context = context_text.strip() or "(কোনো প্রাসঙ্গিক অংশ পাওয়া যায়নি।)"

    return (
        f"কনটেক্সট:\n{cleaned_context}\n\n"
        f"প্রশ্ন:\n{cleaned_question}\n\n"
        "নির্দেশনা: উপরের কনটেক্সট অনুযায়ী সংক্ষিপ্ত, নির্ভুল ও সোর্স-উল্লেখসহ উত্তর দাও।"
    )


if __name__ == "__main__":
    sample_prompt = build_rag_prompt(
        question="কাপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?",
        context_text="[Source 1 | v1_c6_chunk_006 | প্রথম খণ্ড - ষষ্ঠ পরিচ্ছেদ]\nকিয়দ্দূর গমন করিয়া...",
    )
    print("SYSTEM_PROMPT chars:", len(SYSTEM_PROMPT))
    print(sample_prompt)
    