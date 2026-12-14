# Instructions for annotators (Chittagonian → Standard Bangla)

(বাংলা নির্দেশনা নিচে আছে।)

## 1. What you will do

Your sheet has **400 rows**. Each row has:

- `chittagonian` = a sentence in Chittagonian (the source)
- `reference` = a human translation into Standard Bangla
- `prediction` = a translation made by a computer system

You judge **the prediction**. Is it a correct Standard Bangla translation of the Chittagonian sentence?

Each source sentence appears **4 times** with different predictions, in random order. Judge each row on its own. If two rows have exactly the same prediction for the same sentence, give them the same labels.

**Work alone.** Do not talk about the items with the other annotator, and do not look at their file. Please do not use online translators or AI tools.

## 2. Columns you fill (only the yellow columns)

| Column | What to write |
|---|---|
| `status` | **one** of: `exact`, `ok`, `error`, `ref` (see section 3) |
| `categories` | Only when `status` = `error`. One or more error codes, joined with `+`, e.g. `OMI+LEX` |
| `primary_category` | Only when `status` = `error`. The **one** most serious code from `categories` |
| `reference_wrong` | `yes` if the reference itself is wrong, otherwise `no`. Fill it for **every** row |
| `note` | Optional. A short comment, e.g. which word is wrong |

## 3. Status: which one?

Ask these questions in this order:

1. Is the prediction the **same as the reference** (ignore spaces and punctuation)? → `exact`
2. Does it have the **same meaning as the source**, and is it good Standard Bangla, even if the words differ from the reference? → `ok`
   - Synonyms are fine (খুব / অনেক).
   - Spelling variants are fine (কারনে / কারণে, দিবেন / দেবেন).
   - Small grammar differences that do not change meaning are fine (সারারাত / সারারাতে).
3. Is the prediction **correct**, but the **reference is wrong** (typo, missing word, extra word, wrong meaning)? → `ref`, and `reference_wrong` = `yes`
4. Anything else (the meaning is wrong, something is missing or added, a dialect word is left, the Bangla is broken) → `error`

`reference_wrong` can also be `yes` when `status` is `error` (both the reference and the prediction are wrong).
Always compare with **the Chittagonian source**. The reference is a help, not the final truth.

## 4. Error codes (use only these 11)

| Code | Name | Use it when… |
|---|---|---|
| `OMI` | Omission | A word or phrase from the source is **missing** |
| `ADD` | Addition | The prediction has an **extra** word that is not in the source |
| `LEX` | Wrong word | A word is translated with a **different meaning** |
| `MOR` | Wrong form | Right word, **wrong ending**: tense, person, case (e.g. যাবো → গিয়েছি, বাবার → বাবা) |
| `UNT` | Untranslated | A Chittagonian word is **left as it is** (or only lightly changed) instead of Standard Bangla |
| `PRN` | Politeness | Pronoun or verb **politeness level** changed (তুই / তুমি / আপনি, করেছিস / করেছ / করেছেন) |
| `NEG` | Negation | **"না/নেই" is lost or added**, so the meaning flips |
| `ORD` | Word order | Right words, **wrong order**, and it sounds wrong or changes meaning |
| `REP` | Repetition | A word or phrase is **repeated** without reason (দেখলে দেখলে) |
| `HAL` | Unrelated | Fluent Bangla, but **mostly unrelated** to the source. Use `HAL` alone, without other codes |
| `OTH` | Other | Any other problem. Explain it in `note` |

**Choosing `primary_category`.** Pick the error that hurts the meaning most. If you are unsure, take the first code from this list that appears in your `categories`:

`HAL` > `NEG` > `OMI` > `LEX` > `UNT` > `ADD` > `MOR` > `PRN` > `ORD` > `REP` > `OTH`

## 5. Examples

These are **made-up predictions** written only to show each label. They are not from your sheet.

| Chittagonian source | Reference | Prediction | status | categories | primary | ref. wrong |
|---|---|---|---|---|---|---|
| ও মা অ্যাঁই সাজেকঅত যাইয়্যুম | ও মা আমি সাজেকে যাবো | ও মা আমি সাজেকে যাবো | exact | | | no |
| তোঁয়ারে চ্যাঁইতে বহুত ভদ্র মনত অইলদে | তোমাকে দেখতে খুব ভদ্র মনে হচ্ছে | তোমাকে দেখতে অনেক ভদ্র মনে হচ্ছে | ok | | | no |
| অনে অ্যাঁরে ছাড়ি চলি যাইবেন | আপনি আমাকে ছেড়ে চলে যাবেন | আপনি ছেড়ে চলে যাবেন | error | OMI | OMI | no |
| কারিগর ভাঙ্গা ঘরত থাহে | কারিগর ভাঙ্গা ঘরে থাকে | কারিগর সবসময় ভাঙ্গা ঘরে থাকে | error | ADD | ADD | no |
| ফোয়ার মত ফোয়া অইলে গম | ছেলের মত ছেলে হলে ভাল | মেয়ের মত মেয়ে হলে ভাল | error | LEX | LEX | no |
| ও মা অ্যাঁই সাজেকঅত যাইয়্যুম | ও মা আমি সাজেকে যাবো | ও মা আমি সাজেকে গিয়েছি | error | MOR | MOR | no |
| বদ্দা বিদেশত তুন টিঁয়া ফাঠাতে | ভাই বিদেশ থেকে টাকা পাঠাতে | বদ্দা বিদেশ থেকে টাকা পাঠাতে | error | UNT | UNT | no |
| অনে অ্যাঁরে ছাড়ি চলি যাইবেন | আপনি আমাকে ছেড়ে চলে যাবেন | তুমি আমাকে ছেড়ে চলে যাবে | error | PRN | PRN | no |
| কাডার লাই গিলিত ন ফারি | কাঁটার জন্য গিলতে পারি না | কাঁটার জন্য গিলতে পারি | error | NEG | NEG | no |
| বেক্কিছু চিন্তা গরে দরজা বন্ধ গরে | সবকিছু চিন্তা করে দরজা বন্ধ করে | সবকিছু চিন্তা চিন্তা করে দরজা বন্ধ করে | error | REP | REP | no |
| ডঁর দিম ডঁর মাছ | বড় ডিম বড় মাছ | আমি কাল বাজারে যাবো | error | HAL | HAL | no |
| অনে অ্যাঁরে ছাড়ি চলি যাইবেন | আপনি আমাকে ছেড়ে চলে যাবেন | তুমি ছেড়ে চলে যাবে | error | OMI+PRN | OMI | no |
| ডঁর দিম ডঁর মাছ | বড় ডিম বড় | বড় ডিম বড় মাছ | ref | | | yes |

(Last row: the reference was cut short on purpose for this example. মাছ is missing from the reference, the prediction is correct, so the status is `ref`.)

## 6. When you finish

- Please use the Excel file (`.xlsx`). Fill it, save it, and send it back. The yellow columns have drop-down lists.
- The `.csv` file has the same rows. Use it only if you cannot open `.xlsx` (for example in Google Sheets or LibreOffice). If you edit the `.csv` in Excel, save with **"CSV UTF-8 (Comma delimited)"**, otherwise the Bangla letters break.
- Do not change, delete or sort-and-save the first four columns or the `item_id` numbers. Sorting while you work is fine.
- Rename the file with your name, e.g. `annotator_A_Rahim.xlsx`.

---

# বাংলা নির্দেশনা

## ১. কী করবেন

আপনার শিটে **৪০০টি সারি** আছে। প্রতিটি সারিতে:

- `chittagonian` = চাটগাঁইয়া ভাষার একটি বাক্য (মূল বাক্য)
- `reference` = একজন মানুষের করা প্রমিত বাংলা অনুবাদ
- `prediction` = কম্পিউটারের করা অনুবাদ

আপনি **`prediction`** বিচার করবেন: এটি কি চাটগাঁইয়া বাক্যের সঠিক প্রমিত বাংলা অনুবাদ?

প্রতিটি মূল বাক্য ভিন্ন ভিন্ন অনুবাদসহ **৪ বার** আসবে, এলোমেলো ক্রমে। প্রতিটি সারি আলাদাভাবে বিচার করুন। একই বাক্যের জন্য দুটি `prediction` হুবহু এক হলে দুটিতে একই লেবেল দিন।

**একা কাজ করুন।** অন্য অ্যানোটেটরের সাথে বাক্যগুলো নিয়ে আলোচনা করবেন না, তাঁর ফাইলও দেখবেন না। অনলাইন অনুবাদক বা AI টুল ব্যবহার করবেন না।

## ২. কোন কলাম পূরণ করবেন (শুধু হলুদ কলাম)

- `status`: নিচের চারটির **একটি**: `exact`, `ok`, `error`, `ref`
- `categories`: শুধু `error` হলে। এক বা একাধিক কোড, `+` দিয়ে যুক্ত, যেমন `OMI+LEX`
- `primary_category`: শুধু `error` হলে। `categories` থেকে **সবচেয়ে গুরুতর একটি** কোড
- `reference_wrong`: `reference` নিজেই ভুল হলে `yes`, না হলে `no`। **প্রতিটি সারিতে** দিন
- `note`: ইচ্ছামতো ছোট মন্তব্য, যেমন কোন শব্দটি ভুল

## ৩. কোন `status` দেবেন?

এই ক্রমে প্রশ্ন করুন:

১. `prediction` কি `reference`-এর **হুবহু এক** (স্পেস ও যতিচিহ্ন বাদে)? → `exact`
২. শব্দ আলাদা হলেও কি **মূল বাক্যের অর্থ ঠিক আছে** এবং বাংলা শুদ্ধ? → `ok`
   - সমার্থক শব্দ চলবে (খুব / অনেক)।
   - বানানের ভিন্নতা চলবে (কারনে / কারণে, দিবেন / দেবেন)।
   - অর্থ না বদলালে ছোট ব্যাকরণগত পার্থক্য চলবে (সারারাত / সারারাতে)।
৩. `prediction` **ঠিক**, কিন্তু **`reference` ভুল** (বানান ভুল, শব্দ বাদ, বাড়তি শব্দ, ভুল অর্থ)? → `ref`, আর `reference_wrong` = `yes`
৪. বাকি সব ক্ষেত্রে (অর্থ ভুল, কিছু বাদ বা বাড়তি, চাটগাঁইয়া শব্দ রয়ে গেছে, বাংলা ভাঙা) → `error`

`status` = `error` হলেও `reference_wrong` = `yes` হতে পারে (দুটোই ভুল হলে)।
সবসময় **চাটগাঁইয়া মূল বাক্যের** সাথে মিলিয়ে দেখুন। `reference` শুধু সাহায্যের জন্য, চূড়ান্ত সত্য নয়।

## ৪. ভুলের কোড (শুধু এই ১১টি)

- `OMI` (বাদ পড়া): মূল বাক্যের কোনো শব্দ বা অংশ **নেই**
- `ADD` (বাড়তি): মূল বাক্যে নেই এমন **বাড়তি শব্দ** আছে
- `LEX` (ভুল শব্দ): কোনো শব্দের **অর্থ ভুল** হয়েছে
- `MOR` (ভুল রূপ): শব্দ ঠিক, কিন্তু **বিভক্তি/কাল/পুরুষ ভুল** (যাবো → গিয়েছি, বাবার → বাবা)
- `UNT` (অনূদিত নয়): কোনো চাটগাঁইয়া শব্দ **অনুবাদ না করে রেখে দেওয়া** হয়েছে
- `PRN` (সম্বোধন): **তুই / তুমি / আপনি** স্তর বদলে গেছে (করেছিস / করেছ / করেছেন)
- `NEG` (না-বাচক): **"না/নেই" হারিয়ে গেছে বা বাড়তি এসেছে**, ফলে অর্থ উল্টে গেছে
- `ORD` (শব্দক্রম): শব্দ ঠিক, কিন্তু **ক্রম ভুল**, শুনতে ভুল লাগে বা অর্থ বদলায়
- `REP` (পুনরাবৃত্তি): কোনো শব্দ **অকারণে বারবার** এসেছে (দেখলে দেখলে)
- `HAL` (অসম্পর্কিত): বাংলা ঠিকঠাক, কিন্তু **মূল বাক্যের সাথে প্রায় সম্পর্কহীন**। শুধু `HAL` লিখুন, অন্য কোড নয়
- `OTH` (অন্যান্য): অন্য যেকোনো সমস্যা। `note`-এ লিখে দিন

**`primary_category` বাছাই:** যে ভুল অর্থের সবচেয়ে বেশি ক্ষতি করে সেটি নিন। নিশ্চিত না হলে, এই তালিকায় আপনার `categories`-এর যে কোড আগে আসে সেটি নিন:

`HAL` > `NEG` > `OMI` > `LEX` > `UNT` > `ADD` > `MOR` > `PRN` > `ORD` > `REP` > `OTH`

## ৫. উদাহরণ

উপরের ইংরেজি অংশের ৫ নম্বর সারণিটি দেখুন। সেখানকার `prediction`-গুলো শুধু উদাহরণ দেখানোর জন্য বানানো, আপনার শিটের নয়।

## ৬. কাজ শেষে

- অনুগ্রহ করে Excel ফাইল (`.xlsx`) ব্যবহার করুন। পূরণ করে সেভ করে ফেরত পাঠান। হলুদ কলামে ড্রপ-ডাউন তালিকা আছে।
- `.csv` ফাইলে একই সারি আছে। `.xlsx` খুলতে না পারলেই শুধু এটি ব্যবহার করুন। `.csv` Excel-এ সম্পাদনা করলে **"CSV UTF-8 (Comma delimited)"** হিসেবে সেভ করুন, না হলে বাংলা অক্ষর ভেঙে যাবে।
- প্রথম চারটি কলাম বা `item_id` নম্বর বদলাবেন না বা মুছবেন না।
- ফাইলের নামে আপনার নাম যোগ করুন, যেমন `annotator_A_Rahim.xlsx`।
