import re
import sqlite3
from pathlib import Path
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

INPUT_CSV = "naren1705_videos_full.csv"
OUTPUT_XLSX = "naren1705_youtube_database.xlsx"
OUTPUT_DB = "naren1705_youtube_database.db"

# ==============================================================================
# 1. RECOVERED METADATA FOR THE 17 AGE-RESTRICTED VIDEOS
# ==============================================================================
RECOVERED_17 = {
    "AtoDPCtimqQ": {
        "publish_date": "2025-07-20", "like_count": 9, "view_count": 144,
        "speaker": "Dr Samer Elbabaa", "video_type": "Lecture & Panel Discussion",
        "recording_of": "Webinar Symposium (Int. Myelomeningocele Webinar Symposium)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "URMD0RVjS1A": {
        "publish_date": "2021-07-30", "like_count": 9, "view_count": 253,
        "speaker": "Dr Jeffrey H Wisoff", "video_type": "Lecture",
        "recording_of": "Webinar Masterclass (U-PNS Masterclass Series)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "HPjKq6nGOFc": {
        "publish_date": "2021-05-17", "like_count": 26, "view_count": 1157,
        "speaker": "Prof Seow Wan Tew", "video_type": "Lecture",
        "recording_of": "Webinar Symposium (Dr Jim Goodrich Memorial Symposium)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "xmR8C7DxDY8": {
        "publish_date": "2021-05-05", "like_count": 40, "view_count": 2205,
        "speaker": "Prof Marcus Stoodley", "video_type": "Lecture",
        "recording_of": "Webinar Course (Int. Operative Paediatric Spinal Neurosurgery Course)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "HpoeIYqUCkg": {
        "publish_date": "2019-06-02", "like_count": 14, "view_count": 1213,
        "speaker": "Prof Shlomi Constantini", "video_type": "Lecture",
        "recording_of": "Webinar Lecture (Int. Paediatric Neurosurgery Lecture Series IV)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "e43b1D90Xe8": {
        "publish_date": "2019-05-12", "like_count": 18, "view_count": 723,
        "speaker": "Dr Frederick A Boop", "video_type": "Lecture",
        "recording_of": "Webinar Lecture (Int. Paediatric Neurosurgery Lecture Series III)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "XTr676A1RyI": {
        "publish_date": "2019-05-12", "like_count": 17, "view_count": 1052,
        "speaker": "Dr Edward Smith", "video_type": "Lecture",
        "recording_of": "Webinar Lecture (Int. Paediatric Neurosurgery Lecture Series)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "cEek18Cnk14": {
        "publish_date": "2018-08-16", "like_count": 17, "view_count": 1809,
        "speaker": "Dr Komal Prasad Chandrachari", "video_type": "Lecture",
        "recording_of": "In-Person Course Lecture (3rd INRC, Amsterdam 2018)",
        "chair": "Prof Mehmet Zileli", "moderators": "Dr G Narenthiran (Convener)",
    },
    "kw8PkOqPwlQ": {
        "publish_date": "2018-08-04", "like_count": 9, "view_count": 372,
        "speaker": "Dr Gene Bolles", "video_type": "Lecture",
        "recording_of": "In-Person Course Lecture (3rd INRC, Amsterdam 2018)",
        "chair": "Not specified", "moderators": "Dr G Narenthiran (Convener)",
    },
    "qtutoLk9G3U": {
        "publish_date": "2018-07-28", "like_count": 70, "view_count": 5177,
        "speaker": "Prof Hugues Duffau", "video_type": "Lecture",
        "recording_of": "In-Person Course Lecture (3rd INRC, Amsterdam 2018)",
        "chair": "Not specified", "moderators": "Dr G Narenthiran (Convener)",
    },
    "3VwvtE8lHhU": {
        "publish_date": "2018-07-07", "like_count": 4, "view_count": 246,
        "speaker": "Prof Miguel A Arraez", "video_type": "Lecture",
        "recording_of": "In-Person Course Lecture (3rd INRC, Amsterdam 2018)",
        "chair": "Not specified", "moderators": "Dr G Narenthiran (Convener)",
    },
    "c4-wXvDsV1s": {
        "publish_date": "2018-06-03", "like_count": 17, "view_count": 2619,
        "speaker": "Prof Frank Van Calenbergh; Dr Gerald Tuite", "video_type": "Debate",
        "recording_of": "In-Person Course Debate (3rd INRC, Amsterdam 2018)",
        "chair": "Dr George I Jallo", "moderators": "Dr G Narenthiran (Convener)",
    },
    "ifI2wdQTtKg": {
        "publish_date": "2018-06-02", "like_count": 9, "view_count": 956,
        "speaker": "Dr J W Berkelbach van der Sprenkel", "video_type": "Lecture",
        "recording_of": "In-Person Course Lecture (3rd INRC, Amsterdam 2018)",
        "chair": "Prof Miguel A Arraez", "moderators": "Dr G Narenthiran (Convener)",
    },
    "iG804WU335M": {
        "publish_date": "2014-10-17", "like_count": 93, "view_count": 11154,
        "speaker": "Prof Henry Schroeder", "video_type": "Lecture",
        "recording_of": "Webinar Lecture (Int. Neurosurgery Lecture Series)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "7m526ZSp0-M": {
        "publish_date": "2025-07-21", "like_count": 8, "view_count": 118,
        "speaker": "Multiple Speakers (Dr Samer Elbabaa; Prof Graham Fieggen; Dr Adrian Caceres)",
        "video_type": "Symposium / Multi-Lecture",
        "recording_of": "Webinar Symposium (Int. Myelomeningocele Webinar Symposium)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "-1aGQ3Kg2Ck": {
        "publish_date": "2025-06-02", "like_count": 3, "view_count": 120,
        "speaker": "Dr Alan R Cohen", "video_type": "Lecture & MDT Discussion",
        "recording_of": "Webinar Meeting (Paediatric Brain Tumours MDT Webinar)",
        "chair": "Dr G Narenthiran", "moderators": "Dr G Narenthiran",
    },
    "nGVXK6PkzNM": {
        "publish_date": "2024-06-10", "like_count": 5, "view_count": 81,
        "speaker": "Dr G Narenthiran", "video_type": "Lecture / Explanatory",
        "recording_of": "Recorded Educational Lecture",
        "chair": "None", "moderators": "None",
    },
}

# ==============================================================================
# 2. MANUAL OVERRIDES FOR SPECIFIC VIDEOS
# ==============================================================================
MANUAL_OVERRIDES = {
    "z5Ej5s5KSvI": ("Dr George I Jallo", "Lecture", "Webinar Symposium (Paediatric Epilepsy Surgery Symposium)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "zcc81qgNe_A": ("Dr Saadi Ghatan", "Lecture", "Webinar Symposium (Paediatric Epilepsy Surgery Symposium)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "kgPNOV5OPqo": ("Dr James T Rutka", "Lecture", "Webinar Symposium (Paediatric Epilepsy Surgery Symposium)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "Z5-T-VxeMCo": ("Multiple Speakers (Dr James T Rutka; Dr George I Jallo; Dr Saadi Ghatan)", "Symposium / Multi-Lecture", "Webinar Symposium (Paediatric Epilepsy Surgery Symposium)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "-b9X6D22f8I": ("Multiple Speakers (Dr David Limbrick; Dr Babaraj; Dr Eisha Christian; Dr George I Jallo; Dr Douglas Brockmeyer; Dr Elias Rizk)", "Symposium / Multi-Lecture", "Webinar Symposium (Int. Paediatric Chiari Webinar Symposium)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "keFBP6Mr7MI": ("Dr Frederick A Boop; Dr Jason Chiang", "Symposium / Multi-Lecture", "Webinar Symposium (Paediatric Ependymomas & Molecular Techniques)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "JNbWlBpR79A": ("Multiple Speakers (Dr Tobias Langheinrich; Prof Henry Schroeder; Dr G Narenthiran)", "Symposium / Multi-Lecture", "Webinar Symposium (4th Hydrocephalus & CSF Disorders Webinar)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "Ysg2ga8reFY": ("Multiple Speakers (Dr George I Jallo; Dr Elias Rizk; Mr Shailendra Magdum; Prof Uwe Kehler; Dr Samer Elbabaa)", "Symposium / Multi-Lecture", "Webinar Symposium (Christmas Season Lectures 2023)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "ZHKjh1q_EDc": ("Multiple Speakers (Dr Robert E Harbaugh; Dr Cara Sedney; Dr G Narenthiran; Dr Elias Rizk; Dr Nicholas Brandmeir; Dr Ghaith Habboub)", "Course / Multi-Lecture", "Webinar Course (Medical Statistics for Neurosurgeons)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "f8WBMs4Oy1A": ("Multiple Speakers (Dr Douglas Miller; Dr Pratiti Bandopadhayay; Dr Kenneth Aldape; Dr Cynthia Hawkins; Dr Nardin Samuel & Dr Michael Fehlings; Mr G Narenthiran)", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Brain Tumours Course - Day 1)", "Dr Douglas Miller; Dr G Narenthiran", "Dr G Narenthiran"),
    "ZZoKpCt77yI": ("Multiple Speakers (14 International Faculty)", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Brain Tumours Course - Day 2)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "Bda_jnhfr4o": ("Multiple Speakers (Dr Ibrahim Qaddoumi; Dr Daniel Moreira; Dr George I Jallo; Prof Chandrashekhar Deopujari)", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Brain Tumours Course - Day 3)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "erx8Hu3WaS8": ("Multiple Speakers (Prof Dattatraya Muzumdar; Prof Marek Mandera; Prof Llewellyn Padayachy; Dr Dieter Class)", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Brain Tumours Course - Day 4)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "WBLdAIgR3bM": ("Multiple Speakers (Dr Harold Rekate; Dr Jorge Lazareff; Dr Satish Krishnamurthy; Prof Giuseppe Cinalli; Dr Marion Prodhomme; Prof Carmine Mottolese)", "Symposium / Multi-Lecture", "Webinar Symposium (Slit Ventricular Syndrome Symposium)", "Dr G Narenthiran; Dr Carlo", "Dr G Narenthiran"),
    "_13MnXcxE80": ("Multiple Speakers (Dr Edward Monaco; Dr Michael T Lawton; Prof Francesco Signorelli; Prof Chandrashekhar Deopujari; Mr Nitin Patel; Dr Robert F Spetzler)", "Symposium / Multi-Lecture", "Webinar Symposium (Listserv Cavernoma Symposium)", "Dr G Narenthiran; Dr Kevin Cockroft; Mr Ramez Kirollos; Dr Frederick A Boop; Dr Aaron Cohen-Gadol; Prof Maurizio Iacoangeli", "Dr G Narenthiran"),
    "oleJz0HMQ90": ("Multiple Speakers (WNWC-2021 Day 2 Faculty)", "Conference / Multi-Lecture", "Webinar Conference (World Neurosurgery Webinar Conference 2021 - Day 2)", "Dr G Narenthiran; Prof Konstantin Slavin; Prof Tariq Khan; Prof Helio Rubens Machado", "Dr G Narenthiran"),
    "Sxt4X3wkA4M": ("Multiple Speakers (WNWC-2021 Day 1 Faculty)", "Conference / Multi-Lecture", "Webinar Conference (World Neurosurgery Webinar Conference 2021 - Day 1)", "Dr G Narenthiran; Prof André Grotenhuis; Prof Henry Schroeder; Prof Mehmet Zileli; Prof Salman Sharif; Prof Miguel A Arraez", "Dr G Narenthiran"),
    "J-Mei0WDYrM": ("Multiple Speakers (Paediatric Neurosurgery Nursing Faculty)", "Symposium / Multi-Lecture", "Webinar Symposium (Int. Paediatric Neurosurgery Nursing Symposium 2021)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "mcaSboF-JxE": ("Multiple Speakers (Dr Nir Shimony; Dr Daniel Kozyrev; Prof Chandrashekhar Deopujari)", "Journal Club / Multi-Lecture", "Webinar Journal Club (Int. Paediatric Neurosurgery Journal Club, Dec 2020)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "zMxmas2diNQ": ("Multiple Speakers (WNWC-2020 Day 3 Faculty)", "Conference / Multi-Lecture", "Webinar Conference (World Neurosurgery Webinar Conference 2020 - Day 3)", "Dr G Narenthiran; Prof Maurizio Iacoangeli; Prof André Grotenhuis", "Dr G Narenthiran"),
    "f_K1ou8ooiU": ("Multiple Speakers (Prof Maximilian Mehdorn; Dr Nikolaos Syrmos; Dr Serhat P.; Dr Noor ul Huda Maria)", "Conference / Multi-Lecture", "Webinar Conference (World Neurosurgery Webinar Conference 2020 - Day 3)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "YVPmo3lpfRU": ("Multiple Speakers (WNWC-2020 Day 2 Faculty)", "Conference / Multi-Lecture", "Webinar Conference (World Neurosurgery Webinar Conference 2020 - Day 2)", "Dr G Narenthiran; Prof André Grotenhuis; Mr Richard Edwards; Mr Guirish Solanki; Dr Komal Prasad", "Dr G Narenthiran"),
    "QhplkuVcwW0": ("Multiple Speakers (WNWC-2020 Day 1 Faculty)", "Conference / Multi-Lecture", "Webinar Conference (World Neurosurgery Webinar Conference 2020 - Day 1)", "Dr G Narenthiran; Prof Miguel A Arraez; Prof Maurizio Iacoangeli; Dr Russell Andrews; Mr William Lo", "Dr G Narenthiran"),
    "rGd2vwvgZTg": ("Multiple Speakers (11 International Paediatric Spine Faculty)", "Course / Multi-Lecture", "Webinar Masterclass (Operative Paediatric Spinal Surgery)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "bJXQh1jby3g": ("Multiple Speakers (13 International Faculty)", "Symposium / Multi-Lecture", "Webinar Symposium (Paediatric Neurosurgery & COVID-19)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "lcZtAslrJfg": ("Multiple Speakers (13 International Faculty)", "Symposium / Multi-Lecture", "Webinar Symposium (Paediatric Neurosurgery & COVID-19 - Edited)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "NIDWcrqkMIU": ("Multiple Speakers (8 International Faculty)", "Symposium / Multi-Lecture", "Webinar Symposium (Impact of COVID-19 on Neurosurgery)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "cmO2fL94jpg": ("Mr Desiderio Rodrigues; Dr G Narenthiran (with International Panel)", "Roundtable / Discussion", "Webinar Roundtable (Controversies in Paediatric Neurosurgery)", "Dr G Narenthiran", "Dr G Narenthiran; Mr Desiderio Rodrigues"),
    "hM4td1uHQfM": ("Multiple Speakers (7 Paediatric Neurosurgery Faculty)", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course - Day 2)", "Dr Shibu; Dr George I Jallo; Dr Frederick A Boop; Mr Desiderio Rodrigues", "Dr G Narenthiran"),
    "UCDTHedONxg": ("Multiple Speakers (5 Paediatric Neurosurgery Faculty)", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course - Day 2)", "Prof Marek Mandera; Mr Pasquale Gallo", "Dr G Narenthiran"),
    "0q3ZkMmWxF8": ("Multiple Speakers (4 Paediatric Neurosurgery Faculty)", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course - Day 2)", "Dr G Narenthiran; Dr Komal Prasad", "Dr G Narenthiran"),
    "DvsltHe3gco": ("Prof Hannes Haberl; Prof Deepak Gupta", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course - Day 1)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "nPaXGD2MweU": ("US Paediatric Neurosurgeon; Prof Atul Goel", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course - Day 1)", "Mr Guirish Solanki; Dr G Narenthiran", "Dr G Narenthiran"),
    "X4zNwRihWUo": ("Prof Marianne Juhler; Prof Rajat Gupta; Dr Dieter Class; Prof Seow Wan Tew", "Course / Multi-Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course - Day 1)", "Dr G Narenthiran; Session Co-Chairs", "Dr G Narenthiran"),
    "DcL2Lpe4gKs": ("Prof Sushil Patkar; Dr Stacy King; Dr George I Jallo; Penn State Spine Faculty", "Course / Multi-Lecture", "Webinar Course (INRC Spine Surgery Webinar Course)", "Prof Florian Ringel; Dr Komal Prasad", "Dr G Narenthiran"),
    "RhXph0xtyO8": ("Prof Vedantam Rajshekhar; Mr Nicholas Zaris; Prof Jean-Paul Wolinsky; Dr Michael Galgano; Prof Edward Benzel; Prof Richard Fessler; Dr Cara Sedney", "Course / Multi-Lecture", "Webinar Course (INRC Spine Surgery Webinar Course)", "Dr G Narenthiran; Prof Miguel A Arraez; Dr Komal Prasad", "Dr G Narenthiran"),
    "W1htYGbD7j8": ("Prof Mehmet Zileli; Mr Andreas Demetriades; Prof Salman Sharif", "Course / Multi-Lecture", "Webinar Course (INRC Spine Surgery Webinar Course)", "Dr G Narenthiran; Prof Miguel A Arraez", "Dr G Narenthiran"),
    "Qgu8eExCPtc": ("Dr G Narenthiran", "Lecture & Demonstration", "Webinar Demonstration (Machine Learning for Clinicians)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "Pha5whjlek8": ("Dr G Narenthiran", "Lecture & Demonstration", "Webinar Symposium (AI and Neurosurgery)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "LUnrrp9H8n4": ("Dr Laligam Sekhar", "Interview", "Webinar Interview (Conversations with Neurosurgery Leaders & Legends II)", "Dr G Narenthiran (Interviewer)", "Dr G Narenthiran"),
    "8lkNTkznBwQ": ("Prof Harold Rekate; Prof André Grotenhuis", "Debate", "In-Person Course Debate (3rd INRC, Amsterdam 2018)", "Dr George I Jallo", "Dr George I Jallo; Dr G Narenthiran"),
    "52uEAWy-srU": ("Prof Hugues Duffau", "Interview", "Recorded Interview (Montpellier, May 2013)", "Dr G Narenthiran (Interviewer)", "None"),
    "eviSG46hOz8": ("Prof André Grotenhuis", "Lecture", "In-Person Course Lecture (3rd INRC, Amsterdam 2018)", "Not specified", "Dr G Narenthiran (Convener)"),
    "NaunK4OpgvU": ("Dr G Narenthiran / Neurosurgery Research Listserv", "Tribute", "Memorial Tribute Video (Dr James T Goodrich)", "None", "None"),
    "Q0DCeLtFs3o": ("Miss Angela Ai (AI Avatar) / Dr G Narenthiran", "Promo / Announcement", "Webinar Event Announcement (Christmas Lectures 2023)", "Dr G Narenthiran", "None"),
    "VXuEtx93H1o": ("Dr G Narenthiran", "Explanatory / Patient Education", "Patient Education Video (Paediatric Neurosurgery Ward Welcome)", "None", "None"),
    "Jcy_9fq_7tw": ("Dr Alan R Cohen (Promo)", "Promo / Announcement", "Webinar Event Announcement (YouTube Short)", "Dr G Narenthiran", "None"),
    "l1D83WbQPuk": ("Dr Samer Elbabaa (Stream Clip)", "Test / Short Stream Clip", "Livestream Start Clip (Int. Myelomeningocele Webinar Symposium)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "5xN8p08y9Yo": ("Prof Federico Di Rocco (Stream Clip)", "Lecture / Stream Clip", "Webinar Masterclass Clip (Masterclass in Craniofacial Surgery)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "30a7AkCOyZI": ("Spina Bifida Speaker (Stream Clip)", "Lecture / Stream Clip", "Webinar Course Clip (Int. Paediatric Neurosurgery Webinar Course)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "YdeeF8-j3sw": ("Stream Clip / Technical Break", "Test / Short Stream Clip", "Webinar Course Clip (Int. Paediatric Neurosurgery Webinar Course)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "79mb9DejLHw": ("Dr G Narenthiran", "Test", "Multistreaming Technical Test", "None", "None"),
    "ZvOpV12D90g": ("Dr G Narenthiran", "Test", "Livestream Technical Test", "None", "None"),
    "b6zBobam-X0": ("Dr G Narenthiran", "Promo / Announcement", "Promotional Video", "None", "None"),
    "h_c33SDm2D4": ("Dr G Narenthiran", "Explanatory", "Recorded Surgical Anatomy Clip (Orbitozygomatic Approach)", "None", "None"),
    "Umt_6D_sjXs": ("Dr G Narenthiran", "Explanatory", "Recorded Educational Overview (cIMPACT-NOW Update 7)", "None", "None"),
    "F_ZT4O36Nps": ("Dr Eric Schmidt; Dr Helene Villars", "Lecture", "Webinar Masterclass (Masterclass in Neurosurgery Series)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "fYelaYU6w4g": ("Dr Suresh Mukherji; Dr Hemant Parmar", "Lecture", "Webinar Meeting (Paediatric Neurosurgical Oncology MDT)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "Zt0_Vz_McEo": ("Dr Lissa Baird", "Lecture & MDT Roundtable", "Webinar Meeting (Paediatric Brainstem Tumours MDT)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "LzOeAnD7d9g": ("Dr Lissa Baird", "Lecture & MDT Roundtable", "Webinar Meeting (Paediatric Brainstem Tumours MDT - Livestream)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "3Z-tl_XDaYQ": ("Dr Mark S Dias", "Lecture & Panel Discussion", "Webinar Masterclass (Non-Accidental Head Injuries)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "egTo55iR77s": ("Prof Federico Di Rocco", "Lecture & Panel Discussion", "Webinar Masterclass (Masterclass in Craniofacial Surgery)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "aqsMUhO0g9M": ("Dr Edward Smith", "Lecture & Q&A", "Webinar Masterclass (Paediatric Cavernomas)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "V5EwoSJDSFk": ("Dr Jeffrey H Wisoff", "Lecture", "Webinar Masterclass (U-PNS Masterclass Series - Livestream)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "P5awIwRIKzE": ("Dr Suresh Mukherji", "Lecture", "Webinar Lecture (Central Skull Base Neuroradiology - Livestream)", "Dr G Narenthiran", "Dr G Narenthiran; Dr Vithyaa Premjeyanth"),
    "21g1-y2hKQ0": ("Dr Suresh Mukherji", "Lecture", "Webinar Lecture (Central Skull Base Neuroradiology)", "Dr G Narenthiran", "Dr G Narenthiran; Dr Vithyaa Premjeyanth"),
    "5RiA8eZB0uE": ("Dr Suresh Mukherji", "Lecture", "Webinar Masterclass (Masterclass in Neurosurgery - Livestream)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "keA7Dcth2Os": ("Dr Suresh Mukherji", "Lecture", "Webinar Masterclass (Masterclass in Neurosurgery)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "Bs2ioEm5PiU": ("Dr Eric Bouffet", "Keynote Lecture", "Webinar Course (Int. Paediatric Brain Tumours Course - Livestream)", "Dr Steve Lowis", "Dr G Narenthiran"),
    "ihUPGS2zvJ0": ("Dr Eric Bouffet", "Keynote Lecture", "Webinar Course (Int. Paediatric Brain Tumours Course)", "Dr Steve Lowis", "Dr G Narenthiran"),
    "TxRVzE1-4g8": ("Dr Alan R Cohen", "Lecture", "Webinar Course (Int. Paediatric Neuro-oncology Course)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "2bDl_fed-2U": ("Dr Pratiti Bandopadhayay", "Lecture", "Webinar Course (Int. Paediatric Neurosurgical Oncology Course)", "Dr Douglas Miller", "Dr G Narenthiran"),
    "LTpS-n6byZs": ("Dr Kenneth Aldape", "Lecture", "Webinar Course (Int. Paediatric Neurosurgical Oncology Course)", "Dr Douglas Miller; Dr G Narenthiran", "Dr G Narenthiran"),
    "rFW19qQ4Pck": ("Prof Olivier Klein", "Lecture", "Webinar Course (Int. Paediatric Neuro-oncology Course)", "Dr G Narenthiran; Dr Douglas Miller", "Dr G Narenthiran"),
    "hzQ-BoZtqZc": ("Dr Daniel Moreira", "Keynote Lecture", "Webinar Course (Int. Paediatric Neuro-oncology Course)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "4ocsDuJCsds": ("Mr William Lo", "Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course 2020)", "Dr George I Jallo", "Dr G Narenthiran"),
    "TjgIAZE2PwU": ("Prof Miguel A Arraez", "Lecture", "Webinar Symposium (Dr Fred Gentili Memorial Symposium)", "Mr Daniel Holsgrove", "Dr G Narenthiran"),
    "WGrLNpPGhag": ("Dr Robert F Spetzler", "Lecture", "Webinar Symposium (Dr Fred Gentili Memorial Symposium)", "Mr Daniel Holsgrove", "Dr G Narenthiran"),
    "LUvm6HoqlVc": ("Prof Llewellyn Padayachy", "Lecture", "Webinar Symposium (1st Hydrocephalus & CSF Disorders Symposium)", "Dr G Narenthiran; Dr Essam Elgamal", "Dr G Narenthiran"),
    "vLHmClgr3i8": ("Dr Komal Prasad Chandrachari", "Lecture", "Webinar Symposium (Hydrocephalus & CSF Disorders)", "Dr Essam Elgamal; Dr G Narenthiran", "Dr G Narenthiran"),
    "-Q28Zzbe3Zw": ("Dr Eric Schmidt", "Lecture", "Webinar Symposium (1st Hydrocephalus & CSF Disorders Symposium)", "Dr G Narenthiran; Dr Essam Elgamal", "Dr G Narenthiran"),
    "lRLT-Whza0E": ("Dr Matthew Smyth", "Lecture & Panel Discussion", "Webinar Masterclass (Masterclass in Neurosurgery Series)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "1ngpdLkIACo": ("Prof Mehmet Zileli", "Lecture", "Webinar Course (INRC Spine Surgery Webinar Course 2020)", "Dr G Narenthiran", "Prof Miguel A Arraez; Dr G Narenthiran"),
    "j2iTIDNR5vo": ("Dr Komal Prasad Chandrachari", "Lecture", "Webinar Course (INRC Spine Surgery Webinar Course 2020)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "TPyDLYoo5Jk": ("Dr Zulma Tovar-Spinoza", "Lecture", "Webinar Course (Int. Paediatric Neurosurgery Webinar Course 2020)", "Dr G Narenthiran", "Dr G Narenthiran"),
    "w7DVGgz0hmM": ("Prof Maximilian Mehdorn", "Lecture", "Webinar Conference (1st World Neurosurgery Webinar Conference 2020)", "Dr G Narenthiran", "Dr G Narenthiran"),
}

PERSONAL_TRAVEL_IDS = {
    "TuSr-RnrixU", "zsMDVhBbAbI", "lT2tnGDEhl0", "RP7CZrCSWrI", "dPuiUjWiZac",
    "qHKlpinjnzc", "VKKGEtjaYzE", "wVyf6StBBig", "_eN1ClfTF3Y", "NKoOVHuf1M0",
    "j7SEth93BJY", "38ysXR3y3vQ", "TnHQc5htsSo", "bgNzfsuLPLw",
}

PROMO_IDS = {
    "vrdrc1NsMUU", "SwYZe-lWm10", "Hn1xjHmtY-o", "hoZQTv73TaA", "gwU3JpDtbus",
    "m-3UVeAqF84", "e8xV7PnR1Fg", "UkrETymjDGA", "zUgLOmddI7g", "HP4AB-mmfS0",
    "8bhbYoBVPPs", "Fd4ws40rxV4", "kEMQioxhOm0", "JH-XPmAObLY", "Jp-ecHql4eY",
    "R_NJnijIq2g",
}

# ==============================================================================
# 3. VERIFIED MULTI-LECTURE BREAKDOWN FOR LONG VIDEOS (> 1 HOUR)
#    Tuple format: (start_hms, length_hms, title, speaker, vtype, chair, moderators)
# ==============================================================================
MULTI_LECTURES = {
    "Z5-T-VxeMCo": [
        ("00:07:20", "00:40:50", "How Do I Do It: Hemispherectomy in Children", "Dr James T Rutka", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:48:10", "00:38:40", "Brain Tumours and Epilepsy: When Tumour Removal Is Not Enough", "Dr George I Jallo", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:26:50", "00:33:00", "DBS & RNS Neuromodulation for Paediatric Epilepsy", "Dr Saadi Ghatan", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "-b9X6D22f8I": [
        ("00:04:53", "00:39:00", "Epidemiology and Natural History of Paediatric Chiari", "Dr David Limbrick", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:44:24", "01:12:00", "Neuroradiology of Chiari Malformation", "Dr Babaraj", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:57:26", "00:34:00", "Management of Hydrocephalus and ICP Disorders Associated with Pediatric Chiari", "Dr Eisha Christian", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:32:00", "00:46:00", "Chiari Malformations: Revisited with Controversies", "Dr George I Jallo", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:20:08", "01:11:00", "Complex Paediatric Chiari", "Dr Douglas Brockmeyer", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:32:48", "00:23:10", "Outcome Measures After Surgery for Chiari Malformation: A Comprehensive Review", "Dr Elias Rizk", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "7m526ZSp0-M": [
        ("00:19:16", "01:28:00", "Prenatal Closure of Myelomeningocele - An Update", "Dr Samer Elbabaa", "Lecture & Panel Discussion", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:49:05", "00:48:00", "Post-natal Closure of Myelomeningocele: Tips and Tricks", "Prof Graham Fieggen", "Lecture & Panel Discussion", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:46:37", "00:40:00", "Folate Fortification for the Prevention of Neural Tube Defects", "Dr Adrian Caceres", "Lecture & Panel Discussion", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "keFBP6Mr7MI": [
        ("00:21:27", "01:12:30", "Paediatric Ependymomas", "Dr Frederick A Boop", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:33:57", "00:55:41", "DNA Sequencing and DNA Methylation Techniques", "Dr Jason Chiang", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "JNbWlBpR79A": [
        ("00:09:54", "00:55:00", "Differential Diagnosis of Normal Pressure Hydrocephalus", "Dr Tobias Langheinrich", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:05:48", "00:50:00", "Endoscopic Aqueductoplasty and Aqueductal Stenting", "Prof Henry Schroeder", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:58:00", "00:45:29", "Spaceflight-Associated Ventricular Enlargement & CSF Dynamics in Astronauts", "Dr G Narenthiran", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "Ysg2ga8reFY": [
        ("00:00:00", "00:46:45", "Posterior Fossa Tumours and Hydrocephalus", "Dr George I Jallo", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:46:45", "01:18:58", "Endoscopic Third Ventriculostomy", "Dr Elias Rizk", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:05:43", "00:45:35", "Endoscopic Ventricular Lavage", "Mr Shailendra Magdum", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:51:18", "01:04:24", "Normal Pressure Hydrocephalus: What You Need to Know", "Prof Uwe Kehler", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:55:42", "00:52:59", "Endoscopic Choroid Plexus Cauterisation", "Dr Samer Elbabaa", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "ZHKjh1q_EDc": [
        ("00:23:59", "00:10:45", "Opening Remarks", "Dr Robert E Harbaugh", "Opening Remarks", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:34:44", "00:24:07", "Study Design and Hierarchy of Evidence", "Dr Cara Sedney", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:58:51", "00:48:22", "Statistics Made Easy – Basics of Medical Statistics", "Dr G Narenthiran", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:47:13", "00:27:54", "Comparing Means", "Dr Elias Rizk", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:15:07", "00:26:43", "Comparing Groups with Categorical Variables", "Dr Nicholas Brandmeir", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:41:50", "00:46:00", "Correlation & Regression", "Dr G Narenthiran", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:27:50", "00:28:28", "Survival Analysis", "Dr Ghaith Habboub", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:56:18", "00:13:30", "Demo of DataTab and GraphPad Prism", "Dr G Narenthiran", "Demonstration", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "f8WBMs4Oy1A": [
        ("00:02:10", "01:00:36", "2021 WHO Classification of Paediatric CNS Tumours", "Dr Douglas Miller", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:02:46", "01:00:44", "Molecular Classification of Pediatric Brain Tumours", "Dr Pratiti 'Mim' Bandopadhayay", "Lecture", "Dr Douglas Miller", "Dr G Narenthiran"),
        ("02:03:30", "00:57:55", "DNA Methylation to Resolve Diagnostically Difficult CNS Tumours", "Dr Kenneth Aldape", "Lecture", "Dr Douglas Miller; Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:01:25", "00:56:47", "Pediatric Glioma", "Dr Cynthia Hawkins", "Lecture", "Dr Douglas Miller", "Dr G Narenthiran"),
        ("03:58:12", "00:39:22", "Molecular Biology of Ependymomas", "Dr Nardin Samuel; Dr Michael Fehlings", "Lecture", "Dr Douglas Miller", "Dr G Narenthiran"),
        ("04:37:34", "00:27:05", "Molecular Biology of Medulloblastomas", "Dr G Narenthiran", "Lecture", "Dr Douglas Miller", "Dr G Narenthiran"),
    ],
    "ZZoKpCt77yI": [
        ("00:02:01", "00:25:48", "Ependymomas", "Dr George I Jallo", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:27:49", "00:35:22", "Choroid Plexus Tumours", "Prof Nobuhito Morota", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:03:11", "00:35:59", "Pediatric Pilocytic Astrocytoma", "Dr Nir Shimony", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:39:10", "00:27:02", "Thalamic Tumours", "Prof Dattatraya Muzumdar", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:06:12", "00:30:55", "DIPG / DMG", "Dr Lissa Baird", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:37:07", "00:23:04", "Pediatric Brainstem Tumours - Non-Diffuse Midline Tumours", "Dr George I Jallo", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:00:11", "00:30:52", "Transcranial Approach to Craniopharyngiomas", "Prof Marek Mandera", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:31:03", "00:37:31", "Low-Grade Developmental Epilepsy-Associated Brain Tumours", "Prof Helio Rubens Machado", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:08:34", "00:44:12", "Extended Endonasal Endoscopic Approach to Craniopharyngiomas", "Mr Kumar Abhinav", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:52:46", "00:17:12", "ATRT (Atypical Teratoid Rhabdoid Tumours)", "Prof Ricardo Santos de Oliveira", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:09:58", "00:25:06", "Spinal Intramedullary Tumours", "Prof Olivier Klein", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:35:04", "00:28:15", "Medulloblastoma", "Prof Mohamed El-Beltagy", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("06:03:19", "00:39:40", "Pineal Region Tumours", "Dr Mark Krieger", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("06:42:59", "00:32:02", "Optic Pathway Gliomas", "Dr Elias Rizk", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "Bda_jnhfr4o": [
        ("00:11:23", "00:48:20", "Strategy for Early Diagnosis in Pediatric CNS Tumours", "Dr Ibrahim Qaddoumi", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:59:43", "00:36:15", "Education Intervention in Pediatric Neuro-oncology", "Dr Daniel Moreira", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:35:58", "00:53:06", "Complex Cases I Have Managed and Lessons Learned", "Dr George I Jallo", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:29:04", "01:05:13", "Complex Cases I Have Managed and Lessons Learned", "Prof Chandrashekhar Deopujari", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "erx8Hu3WaS8": [
        ("00:02:07", "00:56:50", "Controversies: Cerebellar Mutism Syndrome", "Prof Dattatraya Muzumdar", "Lecture & Panel Discussion", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:58:57", "01:02:00", "Controversies: When to Stop Excision of Craniopharyngioma", "Prof Marek Mandera", "Lecture & Panel Discussion", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:02:00", "00:54:00", "Controversies: Intraoperative Imaging (iMRI, Ultrasound & Navigation)", "Prof Llewellyn Padayachy", "Lecture & Panel Discussion", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:56:00", "01:30:00", "Controversies: Management of Tumor-Related Hydrocephalus", "Dr Dieter Class", "Lecture & Panel Discussion", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "WBLdAIgR3bM": [
        ("00:00:00", "00:33:00", "Defining Slit Ventricle Syndrome, ICP Dynamics & Subtypes", "Dr Harold Rekate", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:33:17", "00:37:00", "Epistemology, Overdrainage Hypotheses & Clinical Concepts of SVS", "Dr Jorge Lazareff", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:12:03", "00:30:00", "Fluid Dynamics, Shunt Avoidance & Pathophysiology", "Dr Satish Krishnamurthy", "Lecture", "Dr Carlo", "Dr G Narenthiran"),
        ("01:43:30", "00:52:00", "Clinical Management & Surgical Algorithm for Slit Ventricle Syndrome", "Prof Giuseppe Cinalli", "Lecture", "Dr Carlo", "Dr G Narenthiran"),
        ("02:35:42", "00:25:00", "Physics of the Siphoning Effect and Shunt Valve Mechanics", "Dr Marion Prodhomme", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:02:30", "00:50:00", "Cranial Vault Expansion / Posterior Cranial Distraction in SVS", "Prof Carmine Mottolese", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "_13MnXcxE80": [
        ("00:00:50", "01:07:00", "The Role of Radiosurgery for Cavernomas", "Dr Edward Monaco", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:08:22", "01:16:00", "Microsurgical Management & Grading of Brainstem Cavernous Malformations", "Dr Michael T Lawton", "Lecture", "Dr Kevin Cockroft", "Dr G Narenthiran"),
        ("02:25:00", "00:26:00", "Spinal Cord Cavernomas", "Prof Francesco Signorelli", "Lecture", "Mr Ramez Kirollos", "Dr G Narenthiran"),
        ("02:51:49", "00:37:00", "Cavernous Malformations in Children", "Prof Chandrashekhar Deopujari", "Lecture", "Dr Frederick A Boop", "Dr G Narenthiran"),
        ("03:31:05", "00:43:00", "Delayed Enhancement of Cavernomas: Assessing Natural History and Intervention", "Mr Nitin Patel", "Lecture", "Dr Aaron Cohen-Gadol", "Dr G Narenthiran"),
        ("04:17:01", "01:05:00", "Surgical Approaches & Decision-Making for Brainstem & Deep Cavernomas", "Dr Robert F Spetzler", "Lecture", "Prof Maurizio Iacoangeli", "Dr G Narenthiran"),
    ],
    "rGd2vwvgZTg": [
        ("00:00:00", "00:43:11", "Idiopathic Syringomyelia", "Prof Marcus Stoodley", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:43:11", "00:44:19", "Atlanto-Axial Instability", "Prof Atul Goel", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:27:30", "00:45:41", "Selective Functional Dorsal Rhizotomy", "Prof Nobuhito Morota", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:13:11", "01:29:49", "Foramen Magnum Decompression", "Prof Alan R Cohen", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:43:00", "00:46:52", "Intramedullary Spinal Cord Tumours", "Prof George I Jallo", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:29:52", "00:51:25", "Implantation of Baclofen Pump", "Prof Konstantin Slavin", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:21:17", "00:52:56", "Dorsal Spinal Lipoma", "Prof Sandip Chatterjee", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("06:14:13", "00:38:56", "Closure of Myelomeningocele", "Prof Mark S Dias", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("06:53:09", "00:50:19", "Pre-natal Closure of Myelomeningocele", "Prof Samer Elbabaa", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("07:43:28", "00:41:00", "Untethering of Spinal Cord", "Prof Ricardo Santos de Oliveira", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("08:25:00", "00:41:21", "Fetoscopic Closure of Myelomeningocele", "Dr Mari Groves", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "bJXQh1jby3g": [
        ("00:00:31", "00:01:42", "Introduction", "Dr G Narenthiran", "Opening Remarks", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:02:13", "00:24:07", "COVID-19: Low-and-Intermediate Income Countries Perspective", "Prof Nelci Zanon", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:26:20", "00:18:48", "COVID-19: A Japanese Perspective", "Prof Nobuhito Morota", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:45:08", "00:29:38", "COVID-19: A Singaporean Perspective", "Prof Seow Wan Tew", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:14:46", "00:29:04", "COVID-19: An Indian Perspective", "Prof Sandip Chatterjee", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:43:50", "00:17:00", "COVID-19: An Egyptian Perspective", "Prof Mohamed El-Beltagy", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:00:50", "00:31:31", "COVID-19: A Spanish Perspective", "Prof Miguel A Arraez", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:32:21", "00:27:41", "A Perspective from Birmingham Children's Hospital", "Mr Richard Walsh", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:00:02", "00:16:09", "Neurosurgery Research Listserv During the Pandemic", "Dr G Narenthiran", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:16:11", "00:30:48", "The WFNS Foundation", "Prof Miguel A Arraez", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:46:59", "00:29:29", "Neurosurgery Education and Training", "Dr Frederick A Boop", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:16:28", "00:26:02", "Neurosurgery Research", "Dr George Ibrahim", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:42:30", "01:12:17", "Challenges, Strategies & Opportunities for Hospital Systems", "Dr Robert E Harbaugh", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:54:47", "00:36:55", "Paediatric Neurosurgery International Institutions", "Symposium Faculty", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "NIDWcrqkMIU": [
        ("00:00:00", "00:28:23", "A Perspective from Italy", "Prof Francesco Signorelli", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:28:23", "00:44:50", "Challenges for Health Care Systems: Penn State Perspective", "Dr Robert E Harbaugh", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:13:13", "00:26:35", "Challenges in Delivering Paediatric Neurosurgery Care", "Dr James T Rutka", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:39:48", "00:26:07", "Impact on Academic, Training & Continuing Medical Education", "Dr George I Jallo", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:05:55", "00:19:36", "Challenges to Neurosurgical Societies", "Prof J Francisco Salomao", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:25:31", "00:13:40", "Psychological Impact on Neurosurgeons", "Prof André Grotenhuis", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:39:11", "00:33:49", "How to Plan for and Shape Post-COVID-19 Era", "Dr Frederick A Boop", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:13:00", "00:03:14", "Summation and Closing Remarks", "Prof Wolfgang Wagner", "Closing Remarks", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "mcaSboF-JxE": [
        ("00:05:02", "00:57:38", "Journal Club Paper 1: IVH, DRIFT & Endoscopic Ventricular Lavage (Author: Prof Ulrich Thomale)", "Dr Nir Shimony", "Journal Club Presentation", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:02:40", "00:40:00", "Journal Club Paper 2: Neonatal Post-Haemorrhagic Hydrocephalus Consensus (Author: Dr Mohamed El-Dib)", "Dr Daniel Kozyrev", "Journal Club Presentation", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:43:24", "00:42:31", "Management of Tuberculous Meningitis Hydrocephalus", "Prof Chandrashekhar Deopujari", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "hM4td1uHQfM": [
        ("00:00:00", "00:15:16", "MRI-Guided Laser Interstitial Thermal Therapy (LITT) in Paediatric Neurosurgery", "Dr Zulma Tovar-Spinoza", "Lecture", "Dr Shibu; Dr George I Jallo", "Dr G Narenthiran"),
        ("00:15:16", "00:28:00", "Genetics of Epilepsy for the Neurosurgeon", "Dr James T Rutka", "Lecture", "Dr Shibu; Dr George I Jallo", "Dr G Narenthiran"),
        ("00:50:26", "00:36:35", "Intraventricular Tumours & Endoscopic Surgical Techniques", "Prof André Grotenhuis", "Lecture", "Dr Frederick A Boop", "Dr G Narenthiran"),
        ("01:27:01", "00:45:15", "Chiari Malformation: Pathophysiology & Surgical Algorithm", "Mr Guirish Solanki", "Lecture", "Mr Desiderio Rodrigues", "Dr G Narenthiran"),
        ("02:12:16", "00:27:26", "Paediatric Low-Grade Gliomas", "Dr Jeffrey H Wisoff", "Lecture", "Dr Frederick A Boop", "Dr G Narenthiran"),
        ("02:39:42", "00:23:00", "Paediatric Brainstem Tumours", "Dr George I Jallo", "Lecture", "Mr Desiderio Rodrigues", "Dr G Narenthiran"),
        ("03:03:07", "00:40:00", "Paediatric Moyamoya Disease", "Dr Edward Smith", "Lecture", "Dr Frederick A Boop", "Dr G Narenthiran"),
    ],
    "UCDTHedONxg": [
        ("00:06:00", "00:45:00", "Paediatric Craniopharyngiomas", "Prof Chandrashekhar Deopujari", "Lecture", "Prof Marek Mandera; Mr Pasquale Gallo", "Dr G Narenthiran"),
        ("00:51:15", "00:26:00", "Spinal Lipomas & Intraoperative Neurophysiology", "Prof Nobuhito Morota", "Lecture", "Mr Pasquale Gallo; Prof Marek Mandera", "Dr G Narenthiran"),
        ("01:18:00", "00:20:00", "Diagnosis of Brain Death in Children", "Dr Anna Teresa Mazzeo", "Lecture", "Prof Marek Mandera; Mr Pasquale Gallo", "Dr G Narenthiran"),
        ("01:38:00", "00:25:00", "Management of Arachnoid Cysts in Children", "Dr Elias Rizk", "Lecture", "Mr Pasquale Gallo; Prof Marek Mandera", "Dr G Narenthiran"),
        ("02:04:00", "00:23:00", "Cranioplasty in Children", "Dr Jonathan Roth", "Lecture", "Prof Marek Mandera; Mr Pasquale Gallo", "Dr G Narenthiran"),
        ("02:27:14", "00:14:55", "Paediatric Syringomyelia & Failed Foramen Magnum Decompression", "Dr Jonathan Roth", "Lecture", "Prof Marek Mandera; Mr Pasquale Gallo", "Dr G Narenthiran"),
    ],
    "0q3ZkMmWxF8": [
        ("00:11:37", "00:28:00", "Spinal Lipomas in Children", "Prof Sandip Chatterjee", "Lecture", "Dr G Narenthiran; Dr Komal Prasad", "Dr G Narenthiran"),
        ("00:45:33", "00:28:00", "Encephalocele Management", "Prof Ashok Mahapatra", "Lecture", "Dr G Narenthiran; Dr Komal Prasad", "Dr G Narenthiran"),
        ("01:18:22", "00:39:31", "Managing Complex Hydrocephalus & Endoscopic Lavage", "Prof Ulrich Thomale", "Lecture", "Dr G Narenthiran; Dr Komal Prasad", "Dr G Narenthiran"),
        ("01:59:43", "00:16:17", "Pandemic Motivation & Perspective", "Dr Hegde", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "DvsltHe3gco": [
        ("00:00:00", "00:21:26", "Selective Dorsal Rhizotomy (SDR) in Cerebral Palsy", "Prof Hannes Haberl", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:21:26", "00:45:09", "Paediatric Traumatic Brain Injury (TBI) Management", "Prof Deepak Gupta", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "nPaXGD2MweU": [
        ("00:00:00", "00:35:55", "Abusive Head Trauma / Non-Accidental Head Injury in Children", "Invited Paediatric Neurosurgeon (US)", "Lecture", "Mr Guirish Solanki", "Dr G Narenthiran"),
        ("00:35:55", "00:36:15", "Craniovertebral Junction Instability", "Prof Atul Goel", "Lecture", "Mr Guirish Solanki", "Dr G Narenthiran"),
    ],
    "X4zNwRihWUo": [
        ("00:00:00", "00:41:11", "Infantile Hydrocephalus: Management & Long-Term Outcomes", "Prof Marianne Juhler", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:41:11", "00:33:20", "Paediatric Neurorehabilitation Principles", "Prof Rajat Gupta", "Lecture", "Session Co-Chair", "Dr G Narenthiran"),
        ("01:14:31", "00:21:52", "Spinal Malformations & Dermal Sinus Tracts", "Dr Dieter Class", "Lecture", "Session Co-Chair", "Dr G Narenthiran"),
        ("01:36:23", "00:36:17", "Pineal Region Tumour Management", "Prof Seow Wan Tew", "Lecture", "Session Co-Chair", "Dr G Narenthiran"),
    ],
    "DcL2Lpe4gKs": [
        ("00:01:39", "00:37:10", "Lumbar Radiculopathy", "Prof Sushil Patkar", "Lecture", "Prof Florian Ringel; Dr Komal Prasad", "Dr G Narenthiran"),
        ("00:38:49", "00:25:05", "Discitis and Spinal Epidural Abscesses (Spinal Infections)", "Dr Stacy King", "Lecture", "Prof Florian Ringel; Dr Komal Prasad", "Dr G Narenthiran"),
        ("01:03:54", "00:35:04", "Intramedullary Spinal Cord Tumours", "Dr George I Jallo", "Lecture", "Prof Florian Ringel; Dr Komal Prasad", "Dr G Narenthiran"),
        ("01:38:58", "00:32:18", "Cervical Spine Trauma Controversies", "Penn State Spine Faculty", "Lecture", "Prof Florian Ringel; Dr Komal Prasad", "Dr G Narenthiran"),
    ],
    "RhXph0xtyO8": [
        ("00:00:00", "00:36:00", "Tuberculosis of the Cervical Spine", "Prof Vedantam Rajshekhar", "Lecture", "Dr Komal Prasad; Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:36:12", "00:29:00", "Cervical Degenerative Disease & Surgical Approaches", "Mr Nicholas Zaris", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:05:27", "00:50:00", "Metastatic Spinal Disease", "Prof Jean-Paul Wolinsky", "Lecture", "Dr Komal Prasad; Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:56:00", "00:58:00", "Surgical Management of Intradural Extramedullary Spinal Tumours", "Dr Michael Galgano", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:56:00", "01:02:00", "Cervical Spondylotic Myelopathy and Deformity: My Journey", "Prof Edward Benzel", "Lecture", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("04:00:00", "00:40:00", "Surgical Treatments for Thoracic Disc Disease", "Prof Richard Fessler", "Lecture", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("04:41:00", "00:30:37", "Thoracolumbar Fractures & Trauma Classifications", "Dr Cara Sedney", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "W1htYGbD7j8": [
        ("00:00:00", "00:13:03", "Surgery for Lumbar Canal Stenosis", "Prof Mehmet Zileli", "Lecture", "Prof Miguel A Arraez; Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:13:03", "00:32:06", "Cauda Equina Syndrome: Controversies & Management", "Mr Andreas Demetriades", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:45:09", "00:26:42", "Prognostic Imaging & Future Research in Spinal Cord Injury", "Prof Salman Sharif", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "f_K1ou8ooiU": [
        ("00:04:11", "01:00:00", "Deep Brain Stimulation for Movement Disorders", "Prof Maximilian Mehdorn", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:04:00", "00:16:00", "Open Papers: Cervical Trauma & Depressive Disorders After Whiplash", "Dr Nikolaos Ch. Syrmos", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:20:29", "00:15:48", "Microvascular Decompression for Hemifacial Spasm", "Dr Serhat P.", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:36:17", "00:19:53", "Spina Bifida in Pakistan", "Dr Noor ul Huda Maria", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "Sxt4X3wkA4M": [
        ("00:03:54", "00:26:00", "Ventriculosubgaleal Shunt for Temporary CSF Diversion in Paediatric Infective Hydrocephalus", "Dr Vinodh Vayara Perumal", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:30:22", "00:15:40", "Disappearing Cerebral Infarcts", "Dr Sivakumar", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:46:08", "00:20:00", "Acute Cervical Traumatic Spinal Cord Injuries: Single-Center Review", "Dr Sivakumar", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:06:16", "00:35:00", "Global Neurosurgery & Resource-Limited Trauma Care", "Dr Noor ul Huda Maria", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:42:02", "00:15:46", "Acute Subdural Haematoma in Elderly Patients (>65)", "Dr Colum", "Free Paper", "Prof André Grotenhuis; Prof Henry Schroeder", "Dr G Narenthiran"),
        ("01:57:48", "00:12:00", "Combined Approach to Large Clival Chordomas", "Dr Erica Carosi", "Free Paper", "Prof Henry Schroeder; Prof André Grotenhuis", "Dr G Narenthiran"),
        ("02:34:03", "00:23:00", "White Fibre Tract Architecture and Glioma Growth Concepts", "Prof Atul Goel", "Keynote Lecture", "Prof André Grotenhuis; Prof Henry Schroeder", "Dr G Narenthiran"),
        ("02:57:39", "00:17:00", "Connectivity of Supplementary Motor Area & Clinical-Anatomic Analysis of SMA Syndrome", "Dr Abhijeet / Faculty", "Free Paper", "Prof André Grotenhuis", "Dr G Narenthiran"),
        ("03:14:53", "00:15:00", "Free Paper Presentations (Thessaloniki)", "Dr Nikolaos Ch. Syrmos", "Free Paper", "Prof André Grotenhuis", "Dr G Narenthiran"),
        ("03:34:00", "00:42:00", "Update on Management of Aneurysmal Subarachnoid Haemorrhage", "Dr Kevin Cockroft", "Keynote Lecture", "Dr Komal Prasad", "Dr G Narenthiran"),
        ("04:20:00", "00:44:00", "Cervical Spine Biomechanics & Surgery", "Prof Edward Benzel", "Keynote Lecture", "Prof Mehmet Zileli; Prof Salman Sharif", "Dr G Narenthiran"),
        ("05:06:00", "00:40:00", "Basilar Invagination & Central/Axial Atlantoaxial Instability", "Prof Atul Goel", "Keynote Lecture", "Prof Mehmet Zileli; Prof Salman Sharif", "Dr G Narenthiran"),
        ("06:06:33", "00:45:00", "Robotics and Artificial Intelligence in Spine Surgery", "Dr Nicholas Theodore", "Keynote Lecture", "Prof Mehmet Zileli; Prof Salman Sharif", "Dr G Narenthiran"),
        ("06:52:00", "00:15:00", "Microvascular Decompression (Part 1)", "Dr Segura", "Free Paper", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("07:06:47", "00:17:00", "Microvascular Decompression & Perioperative Management", "Dr Rodriguez", "Free Paper", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("07:24:12", "00:19:30", "Endoscopic vs Microscopic Microvascular Decompression for Trigeminal Neuralgia & HFS", "Dr Andres Cervio", "Lecture", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("07:43:47", "00:26:00", "Posterior Fossa Skull Base Microsurgery", "Invited Skull Base Speaker", "Lecture", "Prof Miguel A Arraez", "Dr G Narenthiran"),
    ],
    "oleJz0HMQ90": [
        ("00:00:00", "00:12:00", "Arteriovenous Malformations (AVMs) & Surgical Risk Assessment", "Dr Komal Prasad Chandrachari", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:12:00", "00:27:00", "Collaboration with ENT Colleagues in Lateral Skull Base Surgery", "Italian Skull Base Team (for Dr Messina)", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:48:35", "00:24:00", "Stridor and Sialorrhoea as Initial Manifestations of DISH", "Dr Ali Muhammad", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:51:31", "00:50:00", "Stereotactic & Functional Neurosurgery: Lesioning vs DBS", "Dr Michael Schulder", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:10:07", "00:24:00", "Neurotrauma & Anticoagulation / Chronic Subdural Haematoma", "Dr Corrado Iaccarino", "Lecture", "Prof Konstantin Slavin; Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:34:42", "00:10:00", "Neurotrauma Session Presentation", "Dr Laura Lippa", "Lecture", "Prof Konstantin Slavin; Prof Tariq Khan", "Dr G Narenthiran"),
        ("03:45:00", "00:17:00", "Spinal Missile Injuries & WFNS Neurotrauma Perspective", "Prof Tariq Khan; Dr Andrew Reisner", "Lecture", "Prof Konstantin Slavin", "Dr G Narenthiran"),
        ("04:02:26", "00:38:00", "Neurotrauma Management in India", "Prof Deepak Gupta", "Lecture", "Prof Tariq Khan; Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:40:48", "00:23:00", "Neurotrauma & Functional Neurosurgery Perspectives", "Prof Maximilian Mehdorn", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:04:45", "00:25:00", "Craniofacial Surgery: Neurosurgery & Plastic Surgery Collaboration", "Dr Mutaz Habal", "Keynote Lecture", "Prof Helio Rubens Machado; Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:29:28", "00:25:00", "Paediatric Neurosurgery & Craniopagus Twins", "Prof Deepak Gupta", "Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
        ("05:55:00", "00:36:00", "Clinical Outcomes Research in Paediatric Neurosurgery", "Dr Todd Hankinson", "Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
        ("06:32:24", "00:32:00", "Designing Randomized Controlled Trials in Paediatric Neurosurgery", "Dr Abhaya Kulkarni", "Keynote Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
        ("07:05:00", "00:32:00", "Clinical Registries in Paediatric Neurosurgery & Oncology", "Invited Faculty (Paediatric Session)", "Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
        ("07:38:25", "00:27:00", "CSF Shunt Infections & Quality Improvement", "Dr George I Jallo", "Keynote Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
        ("08:05:24", "00:36:00", "Paediatric Neurosurgery Perspectives from Singapore", "Prof Seow Wan Tew", "Keynote Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
        ("08:42:00", "00:26:00", "Centralization in Paediatric Neurosurgery", "Dr G Narenthiran", "Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
        ("09:08:00", "00:52:00", "Paediatric Neurosurgery Service Delivery & COVID-19 Impact (UK)", "Mr Guirish Solanki", "Keynote Lecture", "Prof Helio Rubens Machado", "Dr G Narenthiran"),
    ],
    "zMxmas2diNQ": [
        ("00:14:40", "00:11:30", "The WFNS Foundation Mission & Outreach", "Prof Miguel A Arraez", "Overview", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("00:26:07", "01:18:00", "Microsurgical Management of Brainstem Cavernomas & Gliomas", "Prof Miguel A Arraez", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:44:52", "00:11:00", "Chronic Subdural Haematoma Following Spinal Anaesthesia", "Dr Daniel Kinyanjui / Kenya", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("01:56:02", "00:09:00", "Pleomorphic Xanthoastrocytoma Case Presentation", "Dr Nuru (Kenyatta National Hospital)", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:05:00", "00:08:00", "Hallermann-Streiff Syndrome Presentation", "Dr Lee", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:13:00", "00:11:00", "Vasopressin in Chronic Pain Pathways", "Dr Martins", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:24:00", "00:21:00", "COVID-19 and Hypothalamic Dysfunction", "Free Paper Presenter", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:45:43", "00:24:00", "Intraoperative Neurophysiology & Brain Mapping Best Practices", "Dr Dimitrios Kefalas", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:10:49", "00:33:00", "Peripheral Nerve & Brachial Plexus Reinnervation Surgery", "Prof Mariano Socolovsky", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:44:00", "00:11:30", "CPA Epidermoid Cyst Surgical Series", "Free Paper Presenter", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:55:30", "00:10:00", "Selective Vestibular Neurotomy for Intractable Meniere's Disease", "Dr Greco", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:06:00", "00:12:00", "Vestibular Schwannoma & Endoscope-Assisted CPA Surgery", "Prof Maurizio Iacoangeli", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:18:30", "00:20:00", "Microvascular Decompression for Trigeminal Neuralgia", "Prof Segura", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:43:15", "01:03:00", "Lessons Learned from 35 Years in Skull Base Surgery", "Prof Fred Gentili", "Keynote Lecture", "Prof Maurizio Iacoangeli", "Dr G Narenthiran"),
        ("05:50:42", "01:00:00", "Endoscopic Skull Base Surgery & 3D Visualization Paradigm Shift", "Mr Gus Alusi", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("06:56:55", "00:56:00", "Clinical Studies, Registries & Real-World Evidence in Neurosurgery", "Dr Robert E Harbaugh", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("07:57:08", "00:40:00", "Molecular Neuro-Oncology & Targeted Therapies in Paediatric Brain Tumours", "Dr Frederick A Boop", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "YVPmo3lpfRU": [
        ("00:13:03", "00:14:40", "Body Weight as a Factor for Post-Operative COVID-19 Risk in Paediatric Patients", "Dr Noor ul Huda Maria", "Free Paper", "Prof André Grotenhuis", "Dr G Narenthiran"),
        ("00:27:50", "00:09:10", "Haemorrhagic Parasagittal Meningioma Case Report", "Dr Darma (Surabaya, Indonesia)", "Free Paper", "Prof André Grotenhuis", "Dr G Narenthiran"),
        ("00:37:01", "00:17:00", "Single-Center Review of Endoscopic Third Ventriculostomy Success Rate", "Dr Vinodh Vayara Perumal", "Free Paper", "Prof André Grotenhuis", "Dr G Narenthiran"),
        ("00:55:10", "00:14:00", "Maternity Care of a Traumatic Spinal Cord Injury Patient", "Dr Noor ul Huda Maria", "Free Paper", "Prof André Grotenhuis", "Dr G Narenthiran"),
        ("01:12:00", "01:27:00", "Connectomics, Awake Brain Mapping & Long-Term Management of Low-Grade Gliomas", "Prof Hugues Duffau", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:41:19", "01:02:00", "Cavernous Sinus, Pituitary & Skull Base Surgery Concepts", "Prof Atul Goel", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:46:13", "00:16:00", "Minimally Invasive Skull Base & Deformity Approaches", "Dr Rossella Fasinella", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:04:04", "00:16:00", "Ozone Nucleolysis vs Surgical Discectomy for Sciatica", "Dr Noor ul Huda Maria", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:23:11", "00:14:00", "Application of a Novel Scanner-Assisted CO2 Laser System in Neurosurgery", "Dr Roberto Colasanti", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:40:00", "00:41:00", "Paediatric Brainstem Tumours: Focal vs Diffuse Management", "Dr George I Jallo", "Keynote Lecture", "Mr Richard Edwards", "Dr G Narenthiran"),
        ("05:21:47", "00:09:30", "Impact of Intraoperative Ultrasound on Seizure Surgery for Focal Cortical Dysplasia", "Russian Paediatric Epilepsy Speaker", "Free Paper", "Mr Richard Edwards", "Dr G Narenthiran"),
        ("05:31:44", "00:14:30", "Advances & Future Perspectives of Intraoperative Neurophysiology", "Dr Dimitrios Kefalas", "Free Paper", "Mr Richard Edwards", "Dr G Narenthiran"),
        ("05:46:34", "00:16:00", "Determinants of Early Post-Operative Mortality in High-Grade Gliomas in Kenya", "Kenyan Neurosurgery Team", "Free Paper", "Mr Richard Edwards", "Dr G Narenthiran"),
        ("06:02:49", "01:06:30", "Endoscopic & Microsurgical Approaches to Third Ventricular Tumours", "Prof André Grotenhuis", "Keynote Lecture", "Mr Richard Edwards", "Dr G Narenthiran"),
        ("07:16:52", "01:23:00", "Surgical Management of Acute Spinal Cord Injury", "Prof Michael Fehlings", "Keynote Lecture", "Mr Guirish Solanki; Dr Komal Prasad", "Dr G Narenthiran"),
        ("08:41:00", "00:43:00", "Minimally Invasive Spinal Deformity & Scoliosis Surgery", "Prof Richard Fessler", "Keynote Lecture", "Mr Guirish Solanki; Dr Komal Prasad", "Dr G Narenthiran"),
        ("09:44:53", "00:05:00", "Spina Bifida Case Report (Tunisia)", "Dr Khalil Ayadi", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("09:49:58", "00:05:00", "Cingulotomy for Non-Oncological Pain: Literature Review", "Dr Gabriela Ferreira Kalkmann", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("09:55:00", "00:07:00", "Mini-Pterional / Temporal Craniotomy Outcomes", "Dr Martin", "Free Paper", "Dr Komal Prasad; Dr G Narenthiran", "Dr G Narenthiran"),
        ("10:05:49", "01:03:00", "Complex Skull Base & Brainstem Tumour Microsurgery", "Dr Laligam Sekhar", "Keynote Lecture", "Prof André Grotenhuis; Dr G Narenthiran", "Dr G Narenthiran"),
    ],
    "QhplkuVcwW0": [
        ("00:15:02", "00:57:00", "Surgical Management of Cerebral Arteriovenous Malformations (AVMs)", "Prof Ramez Kirollos", "Keynote Lecture", "Dr G Narenthiran; Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("01:14:45", "00:19:00", "Epidemiological Study of Spina Bifida in Kenya", "Prof Nimrod Mwang'ombe", "Free Paper", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("01:33:50", "00:20:00", "Stereotactic Lesioning for Tremor in Resource-Limited Settings (NIMHANS)", "Dr Dwarakanath Srinivas", "Lecture", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("01:54:17", "00:10:00", "Systematic Review of Robotic-Assisted Spine Surgery", "Dr Noor ul Huda Maria", "Free Paper", "Prof Miguel A Arraez", "Dr G Narenthiran"),
        ("02:12:18", "00:12:00", "Endoscopic Craniosynostosis & Paediatric Neurosurgery in LMICs", "Dr Noor ul Huda Maria", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:32:00", "00:24:00", "Spinal Degeneration & Instability Concepts (C1-C2 & Facetal Distraction)", "Prof Atul Goel", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("02:57:36", "00:20:00", "Limbic System: Anatomical and Surgical Correlates", "Dr Abhidha Shah", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:20:49", "00:35:00", "Scoliosis Surgery Review for Neurosurgeons", "Prof Mehmet Zileli", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("03:57:00", "00:36:00", "Neuroendoscopy for Hydrocephalus", "Endoscopy Invited Faculty", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("04:35:01", "00:51:00", "State-of-the-Art Management & Controversies in High-Grade Gliomas", "Prof Andreas Unterberg", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:27:00", "00:21:00", "Carotid Endarterectomy / Vascular Tips and Tricks", "Dr Komal Prasad Chandrachari", "Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("05:48:00", "00:38:00", "Decompressive Craniectomy & Cranioplasty Consensus in TBI", "Prof Tariq Khan", "Keynote Lecture", "Mr William Lo; Dr G Narenthiran", "Dr G Narenthiran"),
        ("06:27:00", "00:14:00", "Web-Based Neurosurgical Education During the Pandemic", "Free Paper Presenter", "Free Paper", "Mr William Lo", "Dr G Narenthiran"),
        ("06:41:08", "00:11:00", "May-Thurner Syndrome Encountered in Spine Clinic", "Dr Rahul Srinivasan", "Free Paper", "Mr William Lo", "Dr G Narenthiran"),
        ("06:52:23", "00:11:00", "Surgical Clipping vs Endovascular Coiling for Posterior-Projecting ACom Aneurysms", "Dr Noor ul Huda Maria", "Free Paper", "Mr William Lo", "Dr G Narenthiran"),
        ("07:03:42", "00:14:00", "Bobble-Head Doll Syndrome in Multiloculated Hydrocephalus", "Dr Ramesh", "Free Paper", "Mr William Lo", "Dr G Narenthiran"),
        ("07:25:00", "00:15:00", "Helsinki CT Score & TBI Outcomes in Kenya", "Dr Mwang'ombe / Kenyan Team", "Free Paper", "Prof Maurizio Iacoangeli; Dr G Narenthiran", "Dr G Narenthiran"),
        ("07:43:38", "00:12:00", "Neuro-Oncology Free Paper", "Dr Julio Martin", "Free Paper", "Prof Maurizio Iacoangeli", "Dr G Narenthiran"),
        ("07:55:52", "00:08:00", "Syringomyelia Outcomes Study (Poland)", "Dr Lukasz Antkowiak", "Free Paper", "Prof Maurizio Iacoangeli", "Dr G Narenthiran"),
        ("08:07:26", "00:13:00", "Spinal Dysraphism Scenario in Nepal", "Prof Sharma", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("08:41:37", "00:07:30", "Intramedullary Tuberculoma: Case Report", "Dr Khalil Ayadi", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("08:49:00", "00:15:00", "Complex Cerebral Aneurysms", "Prof Leonidas Quintana", "Keynote Lecture", "Prof Maurizio Iacoangeli; Dr G Narenthiran", "Dr G Narenthiran"),
        ("09:05:00", "00:56:00", "Nuances for Giant and Complex Cerebral Aneurysms", "Dr Robert F Spetzler", "Keynote Lecture", "Prof Maurizio Iacoangeli; Dr G Narenthiran", "Dr G Narenthiran"),
        ("10:02:00", "00:16:00", "Intracranial Haemorrhage in Haemophilia", "Dr Tracy", "Free Paper", "Dr G Narenthiran", "Dr G Narenthiran"),
        ("10:50:31", "00:18:00", "Giant Petrous Apex Osteoma: Rare Case Report", "Free Paper Presenter", "Free Paper", "Dr Russell Andrews", "Dr G Narenthiran"),
        ("11:08:32", "00:20:00", "Pattern of Brain Tumours in Kenya: A Review", "Prof Nimrod Mwang'ombe", "Lecture", "Dr Russell Andrews", "Dr G Narenthiran"),
        ("11:28:00", "00:20:00", "Global Neurosurgery & Mass Casualty Response", "Dr Russell Andrews", "Keynote Lecture", "Dr G Narenthiran", "Dr G Narenthiran"),
    ],
}

# Edited duplicate of COVID-19 Paediatric symposium shares the same 14 talks
MULTI_LECTURES["lcZtAslrJfg"] = MULTI_LECTURES["bJXQh1jby3g"]


def hms_to_sec(hms: str) -> int:
    parts = [int(x) for x in hms.split(":")]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def extract_speaker_from_text(title: str, desc: str) -> str:
    tl, dl = title.lower(), desc.lower()
    if "eposter" in tl or "epost" in tl or tl.startswith("wnwc 2020:"):
        if "ayadi" in tl or "ayadi" in dl:
            return "Dr Khalil Ayadi et al."
        if "syrmos" in tl or "syrmos" in dl:
            return "Dr Nikolaos Ch. Syrmos"
        if "kalkmann" in tl or "kalkmann" in dl:
            return "Dr Gabriela Ferreira Kalkmann et al."
        if "mejdoubi" in tl or "mejdoubi" in dl:
            return "Dr M. Mejdoubi et al." if "Mejdoubi, M" in title else "Dr A. Mejdoubi et al."
        if "vinodh" in tl or "vayara" in tl:
            return "Dr Vinodh Vayara Perumal et al."

    m = re.search(r"(?:Invited\s+(?:Speaker|Lecturer)|Speaker|Lecturer)\s*[:\-]\s*([^\n,;]+)", desc, re.IGNORECASE)
    if m:
        sp = re.sub(
            r"\b(MD|PhD|MB\s*ChB|FRCS\(SN\)|FEBNS|FACS|FAAP|FAANS|MBH|MBA|MPH|MS|MEd|IFAANS|FACR|M\.?Ch)\b\.?",
            "", m.group(1).strip()
        ).strip(" ,.-")
        if sp and len(sp) > 3:
            return sp

    m = re.search(
        r"\b((?:Professor|Prof\.?|Dr\.?|Mr\.?|Pr\.?)\s+[A-Z][a-zA-Z\-\']+(?:\s+[A-Z]\.?)?(?:\s+(?:de|van|der|Santos|Reubens|Rubens|Wan|Tew|El|Al|Di|Chandrachari|[A-Z][a-zA-Z\-\']+)){1,3})",
        title
    )
    if m:
        sp = re.sub(r"\b(MD|PhD|FRCS|FEBNS|FACS|FAAP|FAANS|MBA|MPH|MS|SN|UK|NYU)\b.*$", "", m.group(1).strip()).strip(" ,.-(")
        sp = re.sub(r"^Pr\s+", "Prof ", sp)
        sp = re.sub(r"^Professor\s+", "Prof ", sp)
        return "Dr G Narenthiran" if "Narenthiran" in sp else sp

    if "N Kenichi" in title:
        return "Prof Kenichi Nishiyama"
    return "Dr G Narenthiran"


def extract_chair_mod(desc: str, recording_of: str) -> tuple[str, str]:
    chair, mod = "None", "None"
    m_c = re.search(
        r"(?:Organis(?:er|ed)\s*(?:&|and|at)\s*Chair(?:ed\s*by)?|Co-Chairs?|Chair(?:man|ed\s*by)?)\s*[:;]\s*([^\n]+)",
        desc, re.IGNORECASE
    )
    if m_c:
        c = m_c.group(1).strip()
        if "naren" in c.lower():
            if "elgamal" in c.lower():
                chair = "Dr G Narenthiran; Dr Essam Elgamal"
            elif "miller" in c.lower():
                chair = "Dr Douglas Miller; Dr G Narenthiran"
            else:
                chair = "Dr G Narenthiran"
        else:
            c = re.sub(r"\b(FRCS\(SN\)|FEBNS|MD|PhD|BSc.*|Moderator.*)$", "", c).strip(" ,.;")
            chair = c if c else "Dr G Narenthiran"
    elif "chaired by" in desc.lower():
        m2 = re.search(r"chaired by\s+([^\n,\.]+)", desc, re.IGNORECASE)
        if m2:
            c = m2.group(1).strip()
            chair = "Dr G Narenthiran" if "naren" in c.lower() else c

    m_m = re.search(
        r"(?:Organis(?:er|ed)\s*(?:&|and)\s*Moderat(?:or|ed\s*by)|Moderat(?:or(?:-in-chief)?|ed\s*by))\s*[:;]?\s*([^\n]+)",
        desc, re.IGNORECASE
    )
    if m_m:
        md = m_m.group(1).strip()
        if "naren" in md.lower() or "narnethiran" in md.lower():
            mod = "Dr G Narenthiran"
        elif "jallo" in md.lower():
            mod = "Dr George I Jallo"
        else:
            mod = md.split(",")[0].strip()

    if "Webinar" in recording_of:
        if chair == "None" and ("organis" in desc.lower() or "convener" in desc.lower() or "listserv" in desc.lower()):
            chair = "Dr G Narenthiran"
        if mod == "None" and chair != "None":
            mod = "Dr G Narenthiran"
    elif "3rd INRC" in recording_of:
        if mod == "None":
            mod = "Dr G Narenthiran (Convener)"
        if chair == "None":
            chair = "Not specified"
    return chair, mod


def classify_video(vid: str, title: str, desc: str) -> tuple[str, str, str, str, str]:
    tl, dl = title.lower(), desc.lower()
    if vid in PERSONAL_TRAVEL_IDS:
        return "Dr G Narenthiran", "Personal / Travel Clip", "Personal / Travel Recording", "None", "None"
    if vid in PROMO_IDS:
        chair = "Dr G Narenthiran" if ("chair" in dl or "listserv" in dl) else "None"
        return "Dr G Narenthiran", "Promo / Announcement", "Event / Webinar Announcement", chair, "None"
    if "eposter" in tl or "epost" in tl or tl.startswith("wnwc 2020:"):
        return extract_speaker_from_text(title, desc), "ePoster Presentation", "Webinar Conference ePoster (WNWC-2020)", "None", "Dr G Narenthiran (Organiser)"

    is_translated = any(lang in tl for lang in ["ukranian", "ukrainian", "korean", "japanese", "russian", "spanish", "chinese", "[jpn]"])

    demo_kw = [
        "excel", "slicer", "3d slicer", "power query", "xlstat", "geogebra", "blender",
        "powerpoint", "sectra", "pacs", "matlab", "osirix", "graphpad", "prism", "wizard pro",
        "filemaker", "endnote", "outlook", "meshmixer", "complete anatomy", "3d interactive",
        "calculator", "elogbook", "talk-timer", "database", "neurosoft", "chatgpt", "pubmed",
        "shapr3d", "cad", "3d-computer", "watermark", "nextplot", "icp monitor", "ml/neuralnet",
        "machine learning for neurosurgeons", "type text on the centre", "zoom: how to participate",
        "crosswords", "table of contents", "searching the archieve", "student t-test", "chi-squared",
        "kaplan meier", "sample size", "descriptive stat", "curve fitting", "multivariate analysis",
        "normality tests", "operative log", "rota", "virtual endoscopy", "vascular segmentation",
        "virtual craniotomy", "virtual 'correction'", "prototype valve", "tie-passer", "3d model animation",
    ]
    if any(k in tl for k in demo_kw):
        vtype = "Demonstration (Translated)" if is_translated else "Demonstration / Tutorial"
        if any(k in tl for k in ["virtual endoscopy", "vascular segmentation", "3d model animation", "prototype valve", "tie-passer", "virtual craniotomy", "virtual 'correction'", "xlstat 3dplot"]):
            vtype = "Demonstration"
        rec = "Recorded Software / Technical Demonstration"
        if "masterclass in it" in tl or "masterclass in information" in tl or "masterclass in information technology" in dl:
            rec = "Course Tutorial Excerpt (Masterclass in IT for Physicians)"
        elif "yokohama" in dl or "asian-australasian" in dl:
            rec = "Guest Lecture Demonstration (AACPN Yokohama 2023)"
        return "Dr G Narenthiran", vtype, rec, "None", "None"

    expl_kw = [
        "gravitational valves", "park bench", "astronauts", "positions: lateral", "chronic subdural",
        "three-quarter prone", "there-quarter prone", "evd (external ventricular drain)", "pelvic incidence",
        "randomisation: minimisation", "design stage of research", "decerebrate and decorticate",
        "trigonometry", "law of laplace", "nph and acetazolamide", "starling resistor",
        "eisenhower", "lateral mass screw", "machine learning for doctors", "btf tbi", "mcculloch",
        "orbitozygomatic", "bifrontal decompressive", "post-traumatic hydrocephalus", "icp) waves",
        "cobb angle", "c1-c2 posterior fixation", "cumulative vs average risk", "gate control theory",
        "bernard williams", "meralgia",
    ]
    if any(k in tl for k in expl_kw):
        if any(k in tl for k in ["evd", "park bench", "prone position", "positions: lateral", "screw trajectory", "bony cuts", "orbitozygomatic"]):
            vtype = "Demonstration / Explanatory"
        elif is_translated:
            vtype = "Lecture / Explanatory (Translated)"
        else:
            vtype = "Explanatory"
        rec = "Recorded Lecture (Neurosurgery Research Listserv)" if "decerebrate" in tl else "Recorded Educational / Explanatory Video"
        return "Dr G Narenthiran", vtype, rec, "None", "None"

    if any(k in tl or k in dl for k in ["3rd inrc", "third inrc", "inrc 2018", "inrc-amsterdam", "inrc - amsterdam", "3rd international neurosurgery resident course", "third international neurosurgery"]):
        rec = "In-Person Course Lecture (3rd INRC, Amsterdam 2018)"
    elif "ai and neurosurgery" in dl:
        rec = "Webinar Symposium (AI and Neurosurgery)"
    elif "chiari webinar symposium" in dl:
        rec = "Webinar Symposium (Int. Paediatric Chiari Webinar Symposium)"
    elif "myelomeningocele" in dl and "symposium" in dl:
        rec = "Webinar Symposium (Int. Myelomeningocele Webinar Symposium)"
    elif "brain tumour" in dl and ("symposium" in dl or "oncology webinar" in dl):
        rec = "Webinar Symposium (Int. Brain Tumour / Neurosurgical Oncology Symposium 2025)"
    elif "mdt webinar" in dl or "multi-disciplinary webinar" in dl or "multidisciplinary webinar" in dl:
        rec = "Webinar Meeting (Paediatric Brain Tumours MDT Webinar)"
    elif "goodrich" in dl:
        rec = "Webinar Symposium (Dr Jim Goodrich Memorial Symposium)"
    elif "gentili" in dl:
        rec = "Webinar Symposium (Dr Fred Gentili Memorial Symposium)"
    elif "hydrocephalus" in dl and ("webinar" in dl or "symposium" in dl):
        rec = "Webinar Symposium (Hydrocephalus & CSF Disorders Series)"
    elif "masterclass" in dl or "masterclass" in tl:
        rec = "Webinar Masterclass (Masterclass in Neurosurgery Series)"
    elif "operative paediatric spin" in dl or "paediatric spinal neurosurgery course" in dl:
        rec = "Webinar Course (Int. Operative Paediatric Spinal Neurosurgery Course)"
    elif "family physicians" in tl or "paediatricians" in tl or "general practitioners" in dl:
        rec = "Educational Lecture Series (Paediatric Neurosurgery for Primary Care / Paediatricians)"
    elif "int. neurosurgery lecture series" in tl or "international neurosurgery lecture series" in dl:
        rec = "Webinar Lecture (Int. Neurosurgery Lecture Series)"
    elif "9th annual international neurosurgery conference" in dl:
        rec = "Conference Lecture (9th Annual Int. Neurosurgery Conference 2013/2014)"
    elif "seminar" in dl:
        rec = "Webinar Seminar (Neurosurgery Research Listserv)"
    elif "listserv" in dl:
        rec = "Webinar Lecture (Neurosurgery Research Listserv)"
    else:
        rec = "Webinar Lecture"

    sp = extract_speaker_from_text(title, desc)
    vtype = "Lecture (Translated)" if is_translated else "Lecture"
    chair, mod = extract_chair_mod(desc, rec)
    return sp, vtype, rec, chair, mod


def build_datasets() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(INPUT_CSV)
    video_rows = []

    for _, r in df.iterrows():
        vid = r["video_id"]
        title = str(r["title"]).strip()
        url = str(r["url"]).strip()
        dur_sec = int(r["duration_seconds"])
        hh, rem = divmod(dur_sec, 3600)
        mm, ss = divmod(rem, 60)
        length_norm = f"{hh:02d}:{mm:02d}:{ss:02d}"
        over_1h = "Yes" if dur_sec > 3600 else "No"

        if vid in RECOVERED_17:
            rec17 = RECOVERED_17[vid]
            pub_date = rec17["publish_date"]
            likes = rec17["like_count"]
            views = rec17["view_count"]
            speaker = rec17["speaker"]
            vtype = rec17["video_type"]
            rec_of = rec17["recording_of"]
            chair = rec17["chair"]
            mods = rec17["moderators"]
            recovered = "Yes"
        else:
            pub_date = str(r["publish_date"]) if pd.notna(r["publish_date"]) else ""
            likes = int(r["like_count"]) if pd.notna(r["like_count"]) else None
            views = int(r["view_count"]) if pd.notna(r["view_count"]) else 0
            desc = str(r["description"]) if pd.notna(r["description"]) else ""
            if vid in MANUAL_OVERRIDES:
                speaker, vtype, rec_of, chair, mods = MANUAL_OVERRIDES[vid]
            else:
                speaker, vtype, rec_of, chair, mods = classify_video(vid, title, desc)
            recovered = "No"

        sub_count = len(MULTI_LECTURES.get(vid, []))
        is_multi = "Yes" if sub_count > 0 else ("Yes (Uncaptioned)" if vid == "J-Mei0WDYrM" else "No")

        video_rows.append({
            "Date": pub_date,
            "Title": title,
            "Name of the Speaker or Presenter": speaker,
            "Type of Video": vtype,
            "Recording of What": rec_of,
            "Chair": chair,
            "Moderators": mods,
            "Length": length_norm,
            "URL": url,
            "Likes": likes,
            "Views": views,
            "Video_ID": vid,
            "Source_Tab": r["source_tabs"],
            "Duration_Seconds": dur_sec,
            "Over_1_Hour": over_1h,
            "Multi_Lecture_Video": is_multi,
            "Extracted_Lectures": sub_count,
            "Age_Restricted_Recovered": recovered,
        })

    vdf = pd.DataFrame(video_rows).sort_values(by=["Date", "Title"], ascending=[False, True]).reset_index(drop=True)
    vmap = vdf.set_index("Video_ID").to_dict("index")

    lecture_rows = []
    for vid, talks in MULTI_LECTURES.items():
        if vid not in vmap:
            continue
        p = vmap[vid]
        for idx, (start_hms, seg_len, l_title, l_speaker, l_type, l_chair, l_mod) in enumerate(talks, start=1):
            start_s = hms_to_sec(start_hms)
            deep_url = f"https://www.youtube.com/watch?v={vid}&t={start_s}s" if start_s > 0 else p["URL"]
            lecture_rows.append({
                "Date": p["Date"],
                "Title": l_title,
                "Name of the Speaker or Presenter": l_speaker,
                "Type of Video": l_type,
                "Recording of What": p["Recording of What"],
                "Chair": l_chair,
                "Moderators": l_mod,
                "Length": seg_len,
                "URL": deep_url,
                "Likes": p["Likes"],
                "Views": p["Views"],
                "Start_Timestamp": start_hms,
                "Lecture_Order": idx,
                "Parent_Video_ID": vid,
                "Parent_Video_Title": p["Title"],
            })

    ldf = pd.DataFrame(lecture_rows).sort_values(by=["Date", "Parent_Video_ID", "Lecture_Order"], ascending=[False, True, True]).reset_index(drop=True)
    long_df = vdf[vdf["Over_1_Hour"] == "Yes"].copy().reset_index(drop=True)

    # Complete unified catalog (standalone videos + extracted sub-lectures)
    standalone_part = vdf[vdf["Extracted_Lectures"] == 0][[
        "Date", "Title", "Name of the Speaker or Presenter", "Type of Video",
        "Recording of What", "Chair", "Moderators", "Length", "URL", "Likes", "Views", "Video_ID"
    ]].copy()
    standalone_part.insert(0, "Record_Level", "Standalone Video")
    standalone_part.rename(columns={"Video_ID": "Parent_Video_ID"}, inplace=True)

    sub_part = ldf[[
        "Date", "Title", "Name of the Speaker or Presenter", "Type of Video",
        "Recording of What", "Chair", "Moderators", "Length", "URL", "Likes", "Views", "Parent_Video_ID"
    ]].copy()
    sub_part.insert(0, "Record_Level", "Sub-Lecture (>1hr Video)")

    catalog_df = pd.concat([standalone_part, sub_part], ignore_index=True).sort_values(
        by=["Date", "Parent_Video_ID", "Record_Level"], ascending=[False, True, True]
    ).reset_index(drop=True)

    return vdf, ldf, long_df, catalog_df


def write_sqlite(vdf: pd.DataFrame, ldf: pd.DataFrame) -> None:
    db_path = Path(OUTPUT_DB)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")

    cur.executescript("""
        CREATE TABLE videos (
            video_id TEXT PRIMARY KEY,
            publish_date TEXT,
            title TEXT NOT NULL,
            speaker_presenter TEXT,
            video_type TEXT,
            recording_of TEXT,
            chair TEXT,
            moderators TEXT,
            length_hms TEXT,
            duration_seconds INTEGER,
            url TEXT NOT NULL,
            likes INTEGER,
            views INTEGER,
            source_tab TEXT,
            over_one_hour TEXT,
            multi_lecture_video TEXT,
            extracted_lectures INTEGER,
            age_restricted_recovered TEXT
        );

        CREATE TABLE lectures (
            lecture_id INTEGER PRIMARY KEY AUTOINCREMENT,
            parent_video_id TEXT NOT NULL,
            lecture_order INTEGER NOT NULL,
            publish_date TEXT,
            title TEXT NOT NULL,
            speaker_presenter TEXT,
            video_type TEXT,
            recording_of TEXT,
            chair TEXT,
            moderators TEXT,
            start_timestamp TEXT,
            length_hms TEXT,
            url TEXT NOT NULL,
            parent_likes INTEGER,
            parent_views INTEGER,
            parent_video_title TEXT,
            FOREIGN KEY (parent_video_id) REFERENCES videos(video_id) ON DELETE CASCADE
        );

        CREATE INDEX idx_videos_date ON videos(publish_date);
        CREATE INDEX idx_videos_type ON videos(video_type);
        CREATE INDEX idx_videos_speaker ON videos(speaker_presenter);
        CREATE INDEX idx_lectures_parent ON lectures(parent_video_id);
        CREATE INDEX idx_lectures_speaker ON lectures(speaker_presenter);

        CREATE VIEW v_complete_catalog AS
        SELECT
            'Standalone Video' AS record_level,
            publish_date AS date,
            title,
            speaker_presenter,
            video_type,
            recording_of,
            chair,
            moderators,
            length_hms AS length,
            url,
            likes,
            views,
            video_id AS parent_video_id
        FROM videos
        WHERE extracted_lectures = 0
        UNION ALL
        SELECT
            'Sub-Lecture (>1hr Video)' AS record_level,
            publish_date AS date,
            title,
            speaker_presenter,
            video_type,
            recording_of,
            chair,
            moderators,
            length_hms AS length,
            url,
            parent_likes AS likes,
            parent_views AS views,
            parent_video_id
        FROM lectures;

        CREATE VIEW v_speaker_summary AS
        SELECT
            speaker_presenter,
            COUNT(*) AS appearances,
            SUM(COALESCE(views, 0)) AS total_views,
            SUM(COALESCE(likes, 0)) AS total_likes
        FROM v_complete_catalog
        GROUP BY speaker_presenter
        ORDER BY appearances DESC, total_views DESC;
    """)

    for _, r in vdf.iterrows():
        cur.execute(
            """INSERT INTO videos VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                r["Video_ID"], r["Date"], r["Title"], r["Name of the Speaker or Presenter"],
                r["Type of Video"], r["Recording of What"], r["Chair"], r["Moderators"],
                r["Length"], int(r["Duration_Seconds"]), r["URL"],
                None if pd.isna(r["Likes"]) else int(r["Likes"]), int(r["Views"]),
                r["Source_Tab"], r["Over_1_Hour"], r["Multi_Lecture_Video"],
                int(r["Extracted_Lectures"]), r["Age_Restricted_Recovered"],
            ),
        )

    for _, r in ldf.iterrows():
        cur.execute(
            """INSERT INTO lectures (
                parent_video_id, lecture_order, publish_date, title, speaker_presenter,
                video_type, recording_of, chair, moderators, start_timestamp, length_hms,
                url, parent_likes, parent_views, parent_video_title
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                r["Parent_Video_ID"], int(r["Lecture_Order"]), r["Date"], r["Title"],
                r["Name of the Speaker or Presenter"], r["Type of Video"], r["Recording of What"],
                r["Chair"], r["Moderators"], r["Start_Timestamp"], r["Length"],
                r["URL"], None if pd.isna(r["Likes"]) else int(r["Likes"]),
                int(r["Views"]), r["Parent_Video_Title"],
            ),
        )

    conn.commit()
    conn.close()


def style_table_sheet(ws, df: pd.DataFrame, url_col_name: str = "URL") -> None:
    navy = "1B365D"
    stripe = "F4F7FA"
    border_col = "D9E1EC"

    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor=navy)
    body_font = Font(name="Calibri", size=10, color="1F2937")
    link_font = Font(name="Calibri", size=10, color="0563C1", underline="single")
    stripe_fill = PatternFill("solid", fgColor=stripe)
    thin_side = Side(style="thin", color=border_col)
    cell_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    cols = list(df.columns)
    ws.append(cols)
    for col_idx in range(1, len(cols) + 1):
        c = ws.cell(row=1, column=col_idx)
        c.font = header_font
        c.fill = header_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = cell_border
    ws.row_dimensions[1].height = 28

    url_idx = cols.index(url_col_name) + 1 if url_col_name in cols else -1

    for row_idx, (_, rec) in enumerate(df.iterrows(), start=2):
        vals = [None if pd.isna(rec[col]) else rec[col] for col in cols]
        ws.append(vals)
        is_striped = row_idx % 2 == 0
        for col_idx, col_name in enumerate(cols, start=1):
            c = ws.cell(row=row_idx, column=col_idx)
            c.border = cell_border
            if is_striped:
                c.fill = stripe_fill
            if col_idx == url_idx and c.value:
                c.hyperlink = str(c.value)
                c.font = link_font
                c.alignment = Alignment(vertical="top", wrap_text=False)
            elif col_name in ("Likes", "Views", "Duration_Seconds", "Extracted_Lectures", "Lecture_Order"):
                c.font = body_font
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right", vertical="top")
            elif col_name in ("Date", "Length", "Start_Timestamp", "Over_1_Hour", "Source_Tab", "Age_Restricted_Recovered"):
                c.font = body_font
                c.alignment = Alignment(horizontal="center", vertical="top")
            else:
                c.font = body_font
                c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

    widths = {
        "Record_Level": 24, "Date": 13, "Title": 48, "Name of the Speaker or Presenter": 34,
        "Type of Video": 24, "Recording of What": 38, "Chair": 24,
        "Moderators": 24, "Length": 12, "URL": 44, "Likes": 10, "Views": 12,
        "Video_ID": 15, "Source_Tab": 12, "Duration_Seconds": 16,
        "Over_1_Hour": 13, "Multi_Lecture_Video": 20, "Extracted_Lectures": 17,
        "Age_Restricted_Recovered": 22, "Start_Timestamp": 16, "Lecture_Order": 14,
        "Parent_Video_ID": 16, "Parent_Video_Title": 44,
    }
    for col_idx, col_name in enumerate(cols, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = widths.get(col_name, 18)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{len(df) + 1}"


def write_excel(vdf: pd.DataFrame, ldf: pd.DataFrame, long_df: pd.DataFrame, catalog_df: pd.DataFrame) -> None:
    wb = openpyxl.Workbook()
    v_last = len(vdf) + 1
    l_last = len(ldf) + 1
    c_last = len(catalog_df) + 1

    # Sheet 1: Summary Dashboard
    ws_sum = wb.active
    ws_sum.title = "Summary_Dashboard"
    ws_sum.views.sheetView[0].showGridLines = False

    ws_sum["A1"] = "YouTube Channel Database — Ganesalingam Narenthiran (@naren1705)"
    ws_sum["A1"].font = Font(name="Calibri", size=16, bold=True, color="1B365D")
    ws_sum["A2"] = "Comprehensive archive of all channel videos and expanded per-lecture records (>1 hour multi-lecture videos)"
    ws_sum["A2"].font = Font(name="Calibri", size=10, italic=True, color="4B5563")

    kpis = [
        ("Total Videos Indexed", f"=COUNTA(All_Videos!A2:A{v_last})"),
        ("Videos Over 1 Hour", f'=COUNTIF(All_Videos!O2:O{v_last},"Yes")'),
        ("Extracted Sub-Lectures (>1 hr)", f"=COUNTA(Multi_Lecture_Breakdown!A2:A{l_last})"),
        ("Complete Catalog Entries (Standalone + Sub-Lectures)", f"=COUNTA(Complete_Catalog!A2:A{c_last})"),
        ("Total Channel Views", f"=SUM(All_Videos!K2:K{v_last})"),
        ("Total Channel Likes", f"=SUM(All_Videos!J2:J{v_last})"),
        ("Total Content Hours", f"=ROUND(SUM(All_Videos!N2:N{v_last})/3600, 1)"),
        ("Age-Restricted Videos Recovered", f'=COUNTIF(All_Videos!R2:R{v_last},"Yes")'),
    ]

    ws_sum["A4"] = "Channel KPI"
    ws_sum["B4"] = "Value"
    for col in ("A", "B"):
        ws_sum[f"{col}4"].font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        ws_sum[f"{col}4"].fill = PatternFill("solid", fgColor="1B365D")

    thin = Side(style="thin", color="D9E1EC")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    for i, (label, formula) in enumerate(kpis, start=5):
        ws_sum[f"A{i}"] = label
        ws_sum[f"B{i}"] = formula
        ws_sum[f"A{i}"].font = Font(name="Calibri", size=10, bold=True)
        ws_sum[f"B{i}"].font = Font(name="Calibri", size=11, bold=True, color="1B365D")
        ws_sum[f"B{i}"].number_format = "#,##0.0" if "Hours" in label else "#,##0"
        ws_sum[f"A{i}"].border = bdr
        ws_sum[f"B{i}"].border = bdr

    # Videos by Year table + chart
    year_counts = vdf["Date"].str[:4].value_counts().sort_index()
    ws_sum["D4"] = "Year"
    ws_sum["E4"] = "Videos Published"
    for col in ("D", "E"):
        ws_sum[f"{col}4"].font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        ws_sum[f"{col}4"].fill = PatternFill("solid", fgColor="1B365D")
    for idx, (yr, cnt) in enumerate(year_counts.items(), start=5):
        ws_sum[f"D{idx}"] = yr
        ws_sum[f"E{idx}"] = int(cnt)
        ws_sum[f"D{idx}"].border = bdr
        ws_sum[f"E{idx}"].border = bdr

    chart = BarChart()
    chart.title = "Videos Published per Year (@naren1705)"
    chart.y_axis.title = "Videos"
    chart.x_axis.title = "Year"
    data_ref = Reference(ws_sum, min_col=5, min_row=4, max_row=4 + len(year_counts))
    cats_ref = Reference(ws_sum, min_col=4, min_row=5, max_row=4 + len(year_counts))
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    chart.legend = None
    chart.width = 16
    chart.height = 10
    ws_sum.add_chart(chart, "G4")

    # Top 15 Most Viewed Videos
    top15 = vdf.sort_values("Views", ascending=False).head(15)
    start_row = max(15, 6 + len(year_counts))
    ws_sum[f"A{start_row}"] = "Top 15 Most Viewed Videos"
    ws_sum[f"A{start_row}"].font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    headers = ["Date", "Title", "Speaker / Presenter", "Type of Video", "Length", "Views", "Likes"]
    for c_idx, h in enumerate(headers, start=1):
        cell = ws_sum.cell(row=start_row + 1, column=c_idx, value=h)
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1B365D")
    for offset, (_, r) in enumerate(top15.iterrows(), start=2):
        vals = [
            r["Date"], r["Title"], r["Name of the Speaker or Presenter"], r["Type of Video"],
            r["Length"], int(r["Views"]), None if pd.isna(r["Likes"]) else int(r["Likes"])
        ]
        for c_idx, val in enumerate(vals, start=1):
            cell = ws_sum.cell(row=start_row + offset, column=c_idx, value=val)
            cell.border = bdr
            if c_idx in (6, 7):
                cell.number_format = "#,##0"

    ws_sum.column_dimensions["A"].width = 44
    ws_sum.column_dimensions["B"].width = 48
    ws_sum.column_dimensions["C"].width = 28
    ws_sum.column_dimensions["D"].width = 24
    ws_sum.column_dimensions["E"].width = 18
    ws_sum.column_dimensions["F"].width = 14
    ws_sum.column_dimensions["G"].width = 12

    # Sheet 2: All_Videos
    ws_all = wb.create_sheet("All_Videos")
    style_table_sheet(ws_all, vdf)

    # Sheet 3: Multi_Lecture_Breakdown
    ws_lec = wb.create_sheet("Multi_Lecture_Breakdown")
    style_table_sheet(ws_lec, ldf)

    # Sheet 4: Complete_Catalog
    ws_cat = wb.create_sheet("Complete_Catalog")
    style_table_sheet(ws_cat, catalog_df)

    # Sheet 5: Long_Videos_Index
    ws_long = wb.create_sheet("Long_Videos_Index")
    style_table_sheet(ws_long, long_df)

    wb.save(OUTPUT_XLSX)


def main() -> None:
    vdf, ldf, long_df, catalog_df = build_datasets()
    write_sqlite(vdf, ldf)
    write_excel(vdf, ldf, long_df, catalog_df)
    print(f"Created SQLite DB : {Path(OUTPUT_DB).resolve()} ({len(vdf)} videos, {len(ldf)} sub-lectures)")
    print(f"Created Excel File: {Path(OUTPUT_XLSX).resolve()} (5 sheets, {len(catalog_df)} unified catalog rows)")


if __name__ == "__main__":
    main()
