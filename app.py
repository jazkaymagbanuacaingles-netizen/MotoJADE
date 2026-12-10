import base64
import os
from datetime import date, timedelta

import pandas as pd
import streamlit as st

# ---------------------------------------------------------------
# MotoJade - Motorcycle Maintenance Tracker
# BES 212 Final Project (Python + Streamlit)
# ---------------------------------------------------------------

LOGO = "logo.png"
INTERVALS_FILE = "intervals.csv"
KM_WARN = 500          # "Due Soon" when this many km (or fewer) remain
MONTH_WARN = 1         # "Due Soon" when this many months (or fewer) remain
STATUS_ORDER = {"No data": 0, "OK": 1, "Due Soon": 2, "Overdue": 3}
SHOW_PRIVATE_DETAILS = True   # set False to hide birthdate/address/civil status/religion

RECORD_COLUMNS = [
    "Owner", "Plate", "Model", "Odometer (km)",
    "Oil", "Oil Remaining (km)",
    "Tires", "Tires Remaining (km)",
    "Battery", "Battery Remaining (months)",
    "Overall", "Checked On",
]

STATUS_COLORS = {
    "OK": ("#d4edda", "#155724"),
    "Due Soon": ("#fff3cd", "#856404"),
    "Overdue": ("#f8d7da", "#721c24"),
    "No data": ("#e2e3e5", "#383d41"),
}

TEAM = [
    {
        "name": "Jazkay M. Caingles",
        "role": "Logic & Core Programmer",
        "photo": "jazkay.jpg.jpeg",
        "birthdate": "November 6, 2002",
        "address": "Purok 18 Sta Irene Prosperidad Agusan Del Sur",
        "civil": "Single",
        "religion": "Roman Catholic",
        "education": [
            ("Tertiary", "2025-2026", "Bachelor of Science in Mechanical Engineering, North Eastern Mindanao State University - Bislig Campus"),
            ("Tertiary", "2022-2025", "Bachelor of Science in Management Accounting, Caraga State University Cabadbaran Campus"),
            ("Secondary", "2019-2021", "Accountancy, Business and Management (ABM), Bayugan City Senior High School"),
            ("Secondary", "2015-2019", "Sta Irene National High School"),
            ("Primary", "2009-2015", "Sta Irene Central Elementary School"),
        ],
        "skills": [
            ("Basic 3D CAD Modeling (SolidWorks, AutoCAD, or Fusion 360)", "Sketching parts, creating simple 3D models, and reading basic engineering drawings."),
            ("Microsoft Excel & Data Graphing", "Organizing lab measurements, using formulas, and plotting clean charts for physics and chemistry labs."),
            ("Basic Coding & Problem Solving (Python or MATLAB)", "Writing simple scripts to automate math equations and solve engineering homework problems."),
            ("Hand Tools & Workshop Safety", "Safe use of calipers, rulers, drills, saws, or 3D printers from introductory shop classes or personal projects."),
            ("Technical Lab Report Writing & Teamwork", "Clearly documenting lab procedures, results, and working reliably in group projects."),
        ],
        "hobbies": "Motorcycle riding, weekend road trips, and outdoor photography",
    },
    {
        "name": "Dominic Ace Jamero",
        "role": "UI/UX & Layout Lead",
        "photo": "dominic.jpg",
        "birthdate": "April 18, 2007",
        "address": "Brgy. Kahayagan, Tagbina Surigao Del Sur",
        "civil": "Single",
        "religion": "Roman Catholic",
        "education": [
            ("Tertiary", "2025-2026", "Bachelor of Science in Mechanical Engineering, North Eastern Mindanao State University - Bislig Campus"),
            ("Secondary", "2023-2025", "Science, Technology, Engineering, and Mathematics (STEM), Tagbina National High School"),
            ("Secondary", "2019-2023", "Kahayagan National High School"),
            ("Primary", "2013-2019", "Kahayagan Elementary School"),
        ],
        "skills": [
            ("Scientific Computing (MATLAB or Python Basics)", "Plotting graphs, handling arrays, and solving linear equations from calculus and physics courses."),
            ("2D Drafting & Technical Blueprints (AutoCAD)", "Creating clean orthographic views (top, front, side) with proper dimensions and labels."),
            ("Spreadsheet Modeling (Excel / Google Sheets)", "Using conditional formulas, unit conversions, and trendlines to analyze experimental data."),
            ("Technical Presentation Skills (PowerPoint / Google Slides)", "Turning lab data and design concepts into clear, visual slides for class presentations."),
            ("Structured Analytical Problem Solving", ""),
        ],
        "hobbies": "Speedcubing (Rubik's Cube), recreational motorcycle riding, weightlifting & gym workouts",
    },
    {
        "name": "Elvin P. Luardo",
        "role": "Data, Deployment & QA Lead",
        "photo": "elvin.jpg",
        "birthdate": "April 8, 2007",
        "address": "Brgy. Kahayagan, Tagbina Surigao Del Sur",
        "civil": "Single",
        "religion": "Roman Catholic",
        "education": [
            ("Tertiary", "2025-2026", "Bachelor of Science in Mechanical Engineering, North Eastern Mindanao State University - Bislig Campus"),
            ("Secondary", "2023-2025", "Humanities and Social Sciences (HUMSS), Tagbina National High School"),
            ("Secondary", "2019-2023", "Kahayagan National High School"),
            ("Primary", "2013-2019", "Kahayagan Elementary School"),
        ],
        "skills": [
            ("Basic Computer Skills (Word, Excel, PowerPoint)", "Writing lab reports, making simple charts, and creating class presentations."),
            ("Basic Math & Physics Problem Solving", "Applying algebra, calculus, and basic physics formulas to solve engineering problems."),
            ("Introductory 3D Drawing (AutoCAD or SolidWorks Basics)", "Making simple 2D sketches and basic 3D shapes in beginner classes."),
            ("Teamwork & Communication", "Working well with classmates on group assignments and presenting ideas clearly."),
            ("Time Management & Organization", "Meeting assignment deadlines and keeping neat, accurate lab notes."),
        ],
        "hobbies": "Basketball, volleyball, and competitive/casual chess",
    },
]

# Team photos are embedded (base64 JPEG) so they always show, even if the
# image files are missing from the repo. A missing photo shows initials instead.
PHOTOS = {
    "dominic.jpg": (
        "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"
        "RXCihZWMHDmglpP1GAV0XbbjS3WihrKOeOeCZoex7DkOBXL3xZ0jX3KwXMDd7JYCfoQ4f3KxTwt8Zbr4fyxRt6qy1PIE1K53"
        "6f8AUz2K7tjzd+XauUVj0jrKz60tUdytFUyaN49TM+qM+zh2V8UKiIiDzC9T6ogIiICIiAiIgBERARFC97WglzgAOSSgi4Ql"
        "YFrPxr0hotj21VxZVVTeKamIe7PzxsFz5rz4mNS6jElLZf8Ak1G7bqjOZnD5u7fZB0prHxR0toeIuu1yiE2NqeI9UjvsOFz3"
        "rz4pr1dDJS6ZgbbKc7Cd/qmI+XYLRlXW1FZM6eomkllecue9xJJ+ZKpnHKlbSrul6rrxVvrLhVzVVQ85dJK8ucf3VufIfMbv"
        "yVEfZSn56mf9wQT87YKgdwoih4UpSSdl4CQphbsvOkILrpy+1enbxSXahkMdTSyCRpHy7fQru7QuraXWum6K80hHTOwF7O7H"
        "j9TfsV8/4xgrdPw5+JDtM6hFhrZcW64uwzqO0cvY/fhWlQ66aN1E5rZGFj2hzXbEHgqCN4cAQpo3U2bGH3zRvQH1NsG3Lofb"
        "6LDZ2kdTS3pcDgg8grcg2Vh1FpWnvLDLEBDVAbPHDvquZ2ejMvuw9un1e/cPt5PTVMjnNOwI+ihNU4NVXcaGpt1S6mqozHI3"
        "9nD3CoyAVyMsbjdV28bMpuJJlkmcBup7nCGIlxwvY2NaclWHVN4FJTuYzd52AHJKiTd0ZWSbWe6/jdUXqDT9qy6epf0lw4Y3"
        "u4/QLo7TtgpNJ6dpLNRtAjp4w3ON3Hu4/MlYZ4M+Hr9OUD75dY/+aVwBDXcwx8hv1PdbGn3BJXf6nB9PHdee7vY+plqenPPx"
        "ZU//AOOWSZo3ZWub+7P/AKXO1A/p6ge66O+K2UDS1rjzua3OP/ErmuF2CtvJpRdbbqC66erBU2m41NFKDnqhkLf391uLRfxV"
        "Xy1GOn1LSMucA2M8folx8+xWjZN1IPOFTRp3lo3xh0hrZjW2+6RxVJ/6eoIY/wCwPP2WaggjI4XzaZK+F4cxzmubwQcELZmi"
        "PH3WGj+iH8ablRt/6erJdgf6XchNI07ZK9Wp9C/EZpTVXRTV7zaK12B0VB9Dj8nf+1tSGeKojbLFI2RjhkOYcg/dQhMPKJwi"
        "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"
    ),
    "elvin.jpg": (
        "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBAUEBAYFBQUGBgYHCQ4JCQgICRINDQoOFRIWFhUSFBQXGiEcFxgfGRQUHScd"
        "HyIjJSUlFhwpLCgkKyEkJST/2wBDAQYGBgkICREJCREkGBQYJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQk"
        "JCQkJCQkJCQkJCQkJCT/wAARCAFAATcDASIAAhEBAxEB/8QAHQABAAAHAQEAAAAAAAAAAAAAAAIDBAUGBwgBCf/EAEcQAAED"
        "AwIDBQUGBAQDBgcAAAEAAgMEBREGIRIxQQcTIlFhCBRxgZEjMkJSU6EVQ7HBFmJy0TOCkiQ0Y8Lh8URUZKKy0vD/xAAaAQEA"
        "AwEBAQAAAAAAAAAAAAAAAQIDBAUG/8QAKREBAAICAgIBBAICAwEAAAAAAAECAxEEIRIxQQUTIlEjYRQyM0OBkf/aAAwDAQAC"
        "EQMRAD8A6i90gP8AKagpIByiapyIJPukH6TV77pB+k1TUQSvdYP0mrz3SD9Jv0U4Igk+6U4/lNT3SD9JqnIgk+6QfpNXvukB"
        "/lN+imogle6QfpNT3SD9Jqmogk+6QfpNT3OD9JqnIgle6QfpNXhpID/Kapyp62vpbdTvqKuoip4WDLnyuDWj5lBEKKnG/dNX"
        "vusB/ltWqNU+0jpeySPgtkVReJm83RYZED/qPP5BYZN7Wk8ILjpunLT93FQ4n57KvlC0UmXRDqKAnPdtUQpYMY7pv0XMkntY"
        "3uq/7rZrdCP/ABHvKoD7TmtWuc8QWuRudmNj5fuo84W+3Lqk0dOf5TPonulOP5TPouYaX2r9RRACqsdC8jmfE3P0JWVWb2qr"
        "dUYF0sU9OPzwSh4HyOFPnCPt2b0FFADkRNT3OnPOJq1xZfaI0Fdnhktwmt7ycYqoS1vzcMgfNbCt92obrA2ooKuCqicMh8Ug"
        "cCPkp2rMTHtN9zpyP+E1BR04G0TVORShJ9zp/wBJv0T3SD9JqnIgle6QfpNT3WAfymqaiCV7rAecTV57nB+k1TkQSfdIP0m/"
        "RPdIP0mqciCT7pB+kz6J7pB+k1TkQSfc6f8ASavfdKf9Jqmogle6QfpNRTeQRAREQEREBERAROiICJlEBERACtWo9TWvSltk"
        "uV3q2U1NGOZ3Lj5AcyVFXaktluq2UdTWRxTvGWxk7keeFzl2ydpNvOoK2KaNtX3ThHAXuPAyMDfA8y7qq2tpatdyuF+9p6ru"
        "UksNho4rbA0kCes8Ujh5gcgtVaq1netSkSXe8VVW0Z4WgHuzvzA5LD7g+C/VRqmyxwgu4uAu4Wu9ApdybUT4PfEcIwO7HhA+"
        "Sz3MtYiI9JkskTXHvpS/y4hyUgsMxLoZ3kc8FxVEKGabZwc4jzVPNFLAeFhljAO/hRO1ZOZgPBGyYjzO6pRNK1x44hH88L2G"
        "pmjABeH/ANVVNkbM3hmjaSUPZDVSMAIka4eXEqltfxDbLT9QrfNB3Jyxr+HnspHfscAS7HywVOjel79+Y4cLzwu6Obssl0t2"
        "lak0XK02y4ydxnJY7xN+h5fJYI1rTyk4uoDlG2qdG8Bw4emxUa0mZ37dkdn/ALRWn7/Tspb9Oy2XHAA4smKb1a7p8Cts0Vxo"
        "7lCJaSpinYesbgV876OfhHFjja0525rM9O9o9+0+YprPdpWNYfuOOR8Dnopi8x7VnHE9w7m2RaN7P/aUo73NHQajpobfUOw0"
        "VDH/AGb3fP7vzW7aapjqoWywva9jhkEHOVpFoljNZj2mohRSgREQEREBERAREQEREBERAREQEREBERAREQFYNU3uS3Qtp6aW"
        "KOom27yR2GxN6uKvksjYY3SPcGtaMkk4wFyr2tdp9XXXuWS1PJjp5nNiqT/wy0bYDSPFv1VbW0vSuztDugq3VVdXV7pWsmLY"
        "ZqQtYWcIwCeeRnzO60ZqS6z3Wvc6rl4pn4HE1o3HwCq7nqCouDnRyyEnJJAGxzzVpq43OMUjgCGMPT12WTX0hpYqEOIeJGyj"
        "O7nZBPw6Knnuxhm4WAtbnzUmZ0zWkvdj+yoXSh2e8a13qrxVSZ0vbbgKmINjqJIng53ILSpzK2bh7uUNl6AnmFj0b42nia3P"
        "oSoxcDxAGMYHqnj+iL/tfTTRz7ujeD/l5qCSkmYTwPL2+R2cP91b23F+Ps5XtP5Tv9FUQ3okYe/f1CjUrbhNbJURHDsubjn1"
        "RzmkZdj4gbj4p7/HUHHG3fz2UiYlj8Yx5HopRL0EtHEwhzVEZxIMOIHxUgygE5yD5oDxcxxIiJVbHmIhxJbj8TeSqY62RruL"
        "Ad5kDcq1NcWZ4CR5jmp8dS0jBPC7zTSYlfWzRSsDw4xuO3/oto9kHbdXaIuLLbdJXTWmVwDg7JMX+Yei0tHVva4BxaQqsTxv"
        "YMgjfp0VfS0zFvb6MWm60d7t8FwoKiOopp2B7JI3ZBCrFzL7MXaTFRSu0jcJh3U546OQnYO6sI9V00tYnbC0akREUoEREBER"
        "AREQEREBERAREQERAgBERARFTXCuit9JJUTOaxrGk5ccD6oMM7XdbUek9MyskLZaqpBZFDnntuT6LjC73GWpnc+Z5eSSeHoM"
        "+S2f23a1jvt8kp4XAx05w+XzPkPQLUr5GzAPDc5JOXdAFzWtuXXSnjClbSNMxkJLWt2GQpdwqWt+xiG7ebvJRyVDQ7xPzwg5"
        "VumkyRnZ0m4HkFMdyTMQoZI31D8uzjOwCgkp2gcirkZI4jtvjYKBzXStJ5npgK+9MvHa2Mg32C9ip+Mcsn4K5wUEj5OFrTnH"
        "IK6UNoIYJW92c82OdgqtskQ1pgmVhbbi5vE0dN1TzUzuYG42ysqmpHR8QbTvbnmRuFDQ2GouPEGU7g3P3iFT72u5azx99Qxe"
        "F/AcSNOfNV7QZGeHPLO26vFbpiZkbnd2cs2O3JUrbRNA0EAtB8+SmM1ZVnj2hanA53GQm4HFHzHRV81HM05dGSqEtMb84wrx"
        "aJ9MbY5hEJQ/ctbkc/Ne8W/3W/MKQ8Hi4mhe97xDBz8CrKaVDmtc0ZGPJewSujyOMFp6FUzHuBwdlOY0E4ODlBe6C4S0EsVR"
        "TSOjlY4ObIw8iF3H2Oa/Zr/SMFW8j32mAhqm5yeMDn8CN1wXRSmllazBc0nBC6K9lC4VEWorjScQFNLACWj8wOx/qkdSm0bj"
        "bqVERaMRERAREQEREBERAREQEREBERAREQFhHa3Wso9JVbpJzGzhOQPxnoFm61j2+U8X+B6qomkdlmBEwDbiJ5lVvPS1I3aH"
        "JNzEc7uNw3ySRnn5LHa6vccxx7Y6KudU97VODnEhpKtUzGtDpGDJztlc9Yddp/T2OPggMk+7j0Vr7x0075HHn1VwdLxxuY7J"
        "djA3+qpfdHMjzg7nA9VfelJjaayISyMwDgjCv1qtrZ5HADPDjZS7Zbg8REjBDiwlZxZbE2mPGG5DgMn1XJlza6ehx+NvuWOW"
        "S0yVF1qmhuAxwa3bbcLMG6WjqABJCw8s7bqPTlknbdaqR7cMfLt8MBZvTWvBLnAHyPouXLlmZd+HBFaseodFURxxU4J5K/Ra"
        "bo6aLHAG45ABXuio+6Z4hzU+SEAbk/NYzeXRFIYRNp8T154WNbA5g48/iOeSkVGj6VxcHMy124IHJZx7uAMhuF46DIBITzlP"
        "2oa6m0DTyRkM4iFY63sxdM1xge0u/K5uFuDuG8sBS307DkEbq9ctoZXwUn3Dna66Cr6EOJikHD/lysYkt9RFKWOYc/BdS1Nv"
        "jqY3Mc0EEY3C1Fr3T/8ACKkVHAe7dtxAbBd2DkTM6l5fK4kVjyq1bLxxuw9pBC8ZKWHYEFXispmy/aDBaVb3MDQ4Obu07fBd"
        "0PKmNII695kazkM7refs032Kydo1NTzPAjr4nQgk7cZGW/0wtGMgaXOcP/ZZZoKslg1Ba5mOc19PURuDx08QUT7THp9Ewigg"
        "eZIWPIwXNBIPRRrRkIiICIiAiIgIiICIiAiIgIiICIiAsE7ZbD/HtFVkLY3Pewd40g44ccz9Fnatmponz6fuMUbS6R9O9rQO"
        "ZJGFW3pas6mHz6ulE6ll8BHI5b1z5qzumzCIuLxeqyLVUElJVTsla5ksbiwjyOVitBDLWVPCNz1Cwj06rT30u1msc1wE0rQc"
        "MaMYV/pLA51UyBzBxs3WyezHRbP4M903CZZxsXDkFmEeg6K2nvGhr5CN3HmVxZM0z6ejhwRGplq6zaNflpkiPDx536+qzqjs"
        "A4m4ZgDmVkLKKJuG4AAVY2FkbPCQFxzM2l6eOtax0oaW0shaGhgPmVcBSAN3HRToZmN+8Qo3zxOGeIBPFfyUogxyGymxRh7M"
        "kbBSZblHCwkkDpkrDNT9pEFgY/ie1pA24jzOVemKbTqGeTNFI3Zmda6GliL5HtY0bkkrE7lre2wuLWVMbiNsA7rT9/7Uqq+u"
        "ljLqiVrj4WR7Nx69VY2G8Vhb7vDHTNPIvP8Auu/FwN9y8rL9T71Vuh+q5piH058H+rCuNNqcyNAfAXkc3DAWlIrLe52lst8Y"
        "zPRnF/6JLpW6saZI7yJXDk1z3tz81vP0+NMY+oXj4b+jqO8aJADjyPMKku1mp77RSU9SwOa4bei57p7tqOnrm2+KtrYZ3ODW"
        "s74gE9NycfNZlb7rqiw3S2uvV7hlp55hG6FlU2Rw2z4g3p0ysJ4U1nqWkfUomNWqxvU+m6rT1U+Hhc6LiOHYWPSxcQ4j1G67"
        "HunZ5pq+wtdV00jo5GhwLJCDgjK1drvsIttMxrrFVVMLnNdiOoPG0kdM8wtsN5/1n25M1YmfKvpoGE8Di088YW2vZ7ooZe0G"
        "ipK2ATUtVxRuBbkZAyP6LWVfbZ7bcTT1UTopmHBaRz9V0H7J9M2rvlb3sTSIYhMxxbu13Ln8D+y2n25/iXVLGhrQ0cgML1ec"
        "l6tGQiIgIiICIiAiIgIURAREQEREBERAXjmhwIIyCvU6YQcUdstsNLr260Qp+BoldJHkc2krXUdPHZpDJg8T8EFdNe0rpKka"
        "I9UR1tNBUxRiGSKSQNc8Z2IB3PNcwXK70tS5uPtHNaASNm5C5/Cd6h0xeuomXTGkpYaDTlLU1D2xMEIcSTjosdvvbLabbK9s"
        "snEckMY3dacbHqXUscM1xuVRHR44YWcRGWjyaNgPVSJtLU8T8CN73Hm55zlRTgR7s3tzrz/pDPqnt5oOL7OknefiAFJi7d6c"
        "P+0o6jhJ5gjZYHJp8RMyGRNA9FRzUcbW4cIz8lp/h4v0r/mZ/wBt5WXtNt16yIpGjG/iOMKfXdpOnqKNxmu1PxN5sjPGf2XO"
        "1TT90OKN7mtOxwVMtNklrxmSUxs4uEYGSVz34mOvcz06KfUM1vxiO21r12w2afMULap7XNyHcOAStZXCtqdS1slVVvcW55A8"
        "h5BVN70u23W/3tr5SGYHibsclUdA3FEWtOXffI64W/Gpj90c3JyZbW8cqOmApXOFP9m07HHPCutPWtLRwDiPIknAViklLW7k"
        "5PTHNSpaerNG6cFwaCMtb0C667+HNMxVkz6x3/zELD5ZU2OuqtsvjmZ/lO6wVh4jwhuTnbBJKu7IJO+jjpXva7A4jnbKnc62"
        "Rfc+l61EYam3MqGN+0hcAT14Ttj6qZofTbbwJa6fjMcLw1jRtl3POfRQS2yqbaql87w4d2Sc89lsLsnpY3aUZIWAmSZ5z88f"
        "2XHy8k1puHVxcUXy6lff8UazZRthpri8thYGtD42u2A2HJYXrLtP1ZeYH2m617Y2Z3MEYjcRjlkdFtSnhaB90ctlqztM06YL"
        "i2rY3DX75A2XFgyfl27OVg/HcQxCw6auGq3NjZVOc+CTHHJk4Yd+foenqt/dll0tXZbcBBPPFJPVQsilaDg4Bznyysb0dZIb"
        "DZxUxM+0maCfU/8A8VX3vSsdUYZyzhdMMl3qs78m3luvw6+PwMdqavHcupaKshr6WKqp3h8UrQ9rh1BU9a+7Fbg6bSgoZZOO"
        "Wkkcz/l6LYK9THfzrFnz+fFOLJNJ+BERXZCIiAiIgIiICIiAiIgIiICIiAmMoiDj/wBqW3UVD2p01XdZqtlFW0DZB3DQ53E0"
        "lpaMnA6brR1Q231V4b/DYqmKjyCG1Dg6Q+ecADmvoVrjs609r+h92vVvhnkYwtinLcyQ558JXFPaD2Z1fZjr11mkmMsEjTNR"
        "1AHD3jDy+Y3BU1jtO+lystxpRaKdj8mRgLckbDdWS+3hz6hwhc2OKPZ8h8/IeqqrdTVU1udJO2QOjeYwCMEADb+qsFwo6mRw"
        "lmgf7ox52H4itZ/S9fW1NXXil7vhxNM89XOwFbnVcczhHHGWvIz4XZCq7jRQ1ga+AljgMFrhsoaWzth8THl8pGwYNh808e0b"
        "tKVFxzU8rTzAJwVkXZ9Utmm9yfFxyGQOb8FaZKaWkpJZH0+A1h8ZOVlfYxbm1Vwnq5G5bEA0H1K5ObquOXZwazbNENh6psUV"
        "wsMtO+EBj2YJA5HoVoWOnmoZQ1xxJSymKQf5Sdj8Oa6vkomSUJaQCCOS0P2laVkstyN0hY59HN4Jg0ch5/JcPBz+NvGz0vqf"
        "E3WL1+Fgnt7SRIGFxAGACpXu74mk8EjGdeavdjcyajDHkPdGMBw5Ob0IVwlpg+MtbnB57L3qxGuniRG2LQNpovwtB9Aqymc1"
        "0rRFHjPUhXIWx2chgPyU0UghHFIAwDqdkmjTxU9+L4dO1UjjjLQwfMhbJ7OLa6i0Xa2OGHPi7wj/AFEla5koZdaXOh0/bMyR"
        "h4kq5mjwxs9T9fmt701HDSQR08IxHEwMaPIAYC8f6hkjqsPQ4GLdpul08OOfRWnW1rZdLJI0Y44yHNPzWRMaG4HRWi7P7ynl"
        "hb+LwrgrLvyRvpaobzR2r3aKreWtkcI2gDcnGVk1TLHc6AOpzkQkHB54WMXvSYqn084d4meNueWeoVZp6Z8VVPTu/Ic/RZS7"
        "cdY8dw2X2Pw+73S6MaTwOGf3C2qtedkNJ/2KtrXDeR4YPhzWw17PFjWOHy/1K8W5FpgREXQ4RERAREQEREBERAREQEREBERA"
        "RE6oC539rm2tr7TapYoD77SudLFMBvw9Wf3XRC1b290UdRp+lmeBxMlwFjnvNKeUfDq4WOuXNGO3y550fXf4hsr5ZpjNLxNb"
        "4ubcNAx+yptURNhhbCI8Y5+qgqLDedFSm+26mdV2eSXhmjjGXQ53OQObfI9CqS56wst2HeCpEbv05BghdFMlclYmC2Ocd5rb"
        "4YtIxznYYzCqKUvIbG9uw6tXslztg3NQHHOzWDJKmwS11YCLbap3D9Wb7Ng+qv51r3MrRXy6iNqTVNXFFQMo4MumncBw9QB1"
        "W1OynTot2n6fI4ZZj3rz6nl+yw3Tuh5btdg6plbUVThlzmDwQtHQevqt02qhhtVPHDxAlowvH5vIi/UPX+ncW2OfO0dru2mD"
        "YMFx5LG77Z4rhSy00zA+OQEFpWTi5U/CGluwGDuqGaso5JcE4BPVcEdenrW1rUtA12ibvp64PbbZA6Au4mxSciPIHopclwv8"
        "ILP4OwvHUSjC3rd6Siq6Z3C9rnAbKwW6ipqxx72mic9pwTjmvRxc7JWNPLv9NxzO4nW2raT/ABRWnEdPQ0wP4pJOLHyCvFv7"
        "PJ71O03u8TzszvDTt4G/Vbbo7VbeDApImu/0q70tupYmjgiYMeQUX52S3ymv07FXuY2x6x6ftenaFtNa6OOmi5uI5vPm4ncq"
        "tO2+c5V0qmRBhHCHAdB1VrnkYWeHYjp5Livfc7ddaxWNQhMpBwrfUAucDjm5VTCS7PMKVWjhDSB5pE9MbR2mtvTZ7gy1QM7y"
        "YR8TyeTc8sqCit5p++eBx1UxIc7GzR5BVdoomQF03dhs0mOJwG5V6tdrkutxio4tnyu8Th+FvU/RVrE3mKw3m8Y6zM+mw+zm"
        "jNJpqIluO9e549RyH9FlKk0tPHSU8dPE0NjjaGNA6ABTl71K+NYq+QyX87zf9hREV1BERAREQEREBERAREQEREBEQIGE6p1R"
        "AWL9ounzqHTVRAxpdJH9o0DrjmsoXhGQqXrFqzWWmLJOO8Xr7hoLTju4o/dpBhzWkY8yDj+ioqzStor6l0k9qoX9S50Lcn9l"
        "kOs7YbRql7YcRxyPEzR0LXbOCpiWxgtPMLxZ8qTNf0+m3XJEX/bEqrSNGwhtFSU0Az95sYBH7KB+jKZkfHPK+U+WVlD5BjxE"
        "KTNh7DvzVfOZdFKRHpYbYynsb5TDG2PLcZWFai17eorw6CgtZmiYcF5fjPwWf1tC2WIxu5HmVj7NL0NLUmb7WSRx/E4kBTWY"
        "3uU3ruNROlDBq6Soha98ckLvxNeOR+Ktt0t1z1OHGGvrIIgfD3R4QVmLGU0EZZI1haehCqaJzSwxxsPdg7EDZImIncIms2jU"
        "sM09YtQ2zNMyWWojJ+9PJnCz6y2R9HEHyvD5nbvI5KJlPICSzOFPFW+nbu0tHmk23KY/GNKruTE7iwp5n4WeHkrWL/GwkPx8"
        "FPgropvFH913RZztMWiUyWp2IVDLLxlVEuHHoqR48WOirElvT1jsOwlRDNUhjKeF80pIAjYMucfQKB3hIWVdm0IqdUUxP8pr"
        "3/tj+66MNfO0VcXIyfbrNo+C06V1RcWNay3CibyMlQeHb4c1snS2lYNOwEuf39XIPtJiMfIDoFfsL1epi41Mc7h4efm5c0at"
        "PTwDC9RF0OQREQERCgIiICIiAiIgIiICIiB1REQE6IiAiIgw7tF0y6828VVOziqKfOw5ub1+nNa2mY+MNBOSBwk+q3w5ocCD"
        "vla01fo0WinqLhTTPfC+QExOH/Dz5HyXBysEz+cPU4XK1H27f+MEkcXOx5Lx0rY2Zc7YKJw4s+YVouzniItBxuvKmO3uVv0r"
        "IphVyFgwGjmc8lZbpqCmopXwwlrjnBkd/ZY1qHWMdmpX0rWzGV+wc1pOVgtZdrvXyjuLXWSt2P3SOILpxYfLtSc8R/ctjy6p"
        "YP5wyOhwqabV0jQe5LpXdA0EqzaZF6ZRvzYqFksjyWmficWt+HX6q9RWXUj5HH3+OFryCW09M1oafQnK2+3WJ7lrSc94/Gn/"
        "ANUn+M64PLXCZjhuRgjCjZ2n9yC33pkuNi153U89nVM2pdW3OeeqlfjjM0pwcegVZTaTtYPDTUcDRn7wYlvBM4ssR+elsj1z"
        "FfatlPS0Ukj/AMbmNOG/NZnbmSiIAh8ZcMEeSr7NYaOhgDYoWNzuTjmqueANPh2wuPJaN9KUpruULfAxuST6lSObjgrySRx2"
        "ypLpeEY6qkLWlG93PdZv2SQ8d+mk/JTn9yFr6Wbw+q2H2Nu4rrWDypx/+S7eLH5w8znW/ilttEReu8AREQEREBERAREQEREB"
        "ERAREQEREBEzlEBERAREQFTXGijuNFNSSjwStLT6eqqUIUTG+iJ1O4c/3ehmtVxmpJgWvjcWn1HQqzVsAmGHHqtw9pGlnXSj"
        "NypGE1MDfG0Dd7f9wtPVPGQMZBXi8jDNLPouJyIyV/tRTWSCqjPFEx3xG6OdHQxhhpGHh2zhXGlLgPEoKqISDY4WFbzDvrOp"
        "3C0tv8UBLRGxo9VT1GpnB2Y5AOI74GVPns3fu3DT8lU0mmWE57oZHUrT7jonkX+FDDJLcXB0nE8Z5FZLbaANaC8YHkplHZRC"
        "3AAaq1sBjGBhZ2tMs7TNu5HvEYwFTvcXk7KqdTEjOdlJmc2Fm53VVJnS1VDuFxCpZJMDKjq5gXZ8lbaqsDOuTyAVqwytZOdL"
        "l4+K2X2LOP8AGK4HrAD/APctX0bHPw5/MrZ/Y34b7Vt/+m/8wXVx5/khw8yv8MzLcCJjCL2HgCIiAnREQEREBERAREQEQoEB"
        "ERAREQERN0BERAREQEREHhGVqbtK0jDbJW3KiAZHO8h8QGzXc8j0W2liPaVB3tha4/gmb+4IXPyaxNJ26eJaa5I18tPRMDmj"
        "hUw0hPPZU0kxo5S7m3PJTxco5WjDgvEmH0dZ/aaynZHzwqlkrGN2wrXPWNHNyp3VuW+F2EiW3kvrK5rXcOchTTVxkHkSsXFy"
        "DDku5KU6+sbnxKdTKPOGUurG8O6s1zro258WFaZdQsa04dvhWiepnrnZZkgqYr+2d7x8KquuXhww5JUikhkneHybr2C2vJGd"
        "/Mq70tMIwAQpmVK13O5TKaMMaAVsDsffw6inb+ancP3Cwdseyy/suqWU2qYxIcCSN7B8VpxZ/khlzq/wy3aiha4OaCCCD1Ci"
        "XuPmhERAREQEREBERARMYRAREQEREBERARN+iICIiAiIgIiZCAdgtSaw7RoNR3Wv01Y4m1VPbGtkuFcHeCOTOGxM83Zzn0Cp"
        "O37tjp9IWaosNnqmm91LOFzmHPuzDzJ/zeSxHsZsj7X2M1d2lY4zXStMz3u5uY08IOfjk/NZ5o3SW2D/AJKlVGHEghWSpjfA"
        "4mM7Hor/AD5c4hUU0AcTgb+S+f3qX1PjuFhdPVu/FkeSo6mvlg+/kLIXUwB5YKpKqljkHC5oKtF2c45YrPeHF3hc7KltnqJj"
        "kZCvcun45DljRlRx2d0ZGWq33EfbU1DbTLh0hJV8p6NsTRtyUMLBC0ADcKqYSeaja0V0nQxDGyqGRBQU7S44A2VY1oxgKrSE"
        "hwwMK46aqTS3ukkGxErR9ThUbo+EZ5lXDSNtkuepKKBoOGyd68+TW7/1wteNv7kaY8rX2pmVDe+0m6djfavNb6qSWp0vdAKt"
        "kDtzT8Rw8sPkHA7ct10Nb6+mulDBW0czJqedgkjkYchzTyK0J7VGnoa3SNLe4mD3m1ThrndTFJ4SPk7hKwvsC7a5NIR/wW/S"
        "yS2hzvspCcmmJ/8AL6dF78w+Wl1wikUVdS3Gkiq6OeOeCVocySN2WuHmCp6hAiIgIiICIiAiIgIiICIiAiIdkBERAREQETbz"
        "Vk1FrTT+k6d096u1LRtHJsjxxO+DeZQXvK0j2z9vlPpYy6f05Kyou5HDLUDdlL/u7+iwrta9peW5xSWnRrpaemeOGWte3hke"
        "PJg6D15rQfvD5nulkcXPceIknJJ80S81DWzV1U+eaaSaaQl8kj3Zc5x5kldsdnFohm7LbJa5G4ikt0efi5uc/UrhmpcS9xHk"
        "u7uy+tZX9nmnJ4zkGgiafiG4P7hTrfSYmYncNdXKkkoKyWhnbwzQHhd6jofgVSdzkraGuNJG+wNuFC0C4U7SOHpMz8p9fJa0"
        "a7m0tcx7dnNcMFp6grweVgnHb+n0vE5EZaf3CjqI8Aq3yx88jKvjohIOapJ4QzPRczrWxkghfuNlNnqIxHkOGV5NBxjllSG0"
        "HE7kfmpQ8hy85xlVUcJcRnb081NhpvDj+iq4IWsI4grI0jgiwAMYCniMBTWty3YYUt7g0cwoSgIA3ccAcytk9n1gNqtz7pPH"
        "w1FWPA0jdsfT681YtD6SN7kZc61hFvidmNjhjv3Dr/pH7rY8zuI8I2A6L1+Dx5r+dnh/UOV5T9urW/btGyXsuv3eD+W0j4h7"
        "Vx7STGPiaNsrrD2kbiKHs1qoQcGqmihHr4sn9guR43Yd6L0LPLbX7I+2q5dnNWKSqdJWWSV2X05dl0R/Mzy+HIrrzTOqbTq6"
        "1RXOz1kdVTSDm07tPk4dCvnc9+Vkugu0K9dn90bX2ipLN/tYHHMczfJw/uq6H0DRaH0f7V+nrm6Ol1HRTWmY7d+z7SH/AHH0"
        "W57NqO0ahphU2q40tbE4Z4oZA7/2UIXFERAREQOSIiAiIgIiIBREQEVLcLpRWmlfV3Crhpadm7pJnhrR8ytPaz9qTS9ic+ms"
        "sUl6qG7cbDwQg/6jufkg3UXNaMkjAWCaz7a9G6Ia9ldc2VFS3lTUpEkhPkcbD5rlbXPb1rLWfHDJcDb6J23u1GSwEeruZWtZ"
        "JnSOLnOJJ5k7lEt3669qjUl8c+m0/E2zUh2DweOZw9TyHyWnK68V94q3VlfVTVUxOeOV5c4n4lW3dx3U5rcABSJoeXbk5UYd"
        "hqkhe5KCF/iK699mq9tuXZtT0nFmSgmkgI8hniH9VyERut5ey1qVtDqG4WKV+G1kYmjBPN7dj+39FaB1IwFrgsZ1hoht7Br7"
        "dwQ14HiadmzD19fVZOx2QCpzQRuFXJirkrqzTHltjt5VaLcyWnldT1EL4pWHD2OGCCpFS3jaRjI9VuTUuk6LUsPE8+71jB9n"
        "O0bj0PmFq68WatslT7tXxBrj9yQfdkHof7LxORxLYp3Hp9BxebTNGp6lYhHFjyUTImZ5hRzMIJAAwpRBA3XJp2bTH4b91wUV"
        "MA52+XFU4iLtyVXU4jhYXPOAOpUidI/uo8k8hur5orR0up5G11ex0drYdmnZ1Qf/ANfXqq3SmhZL65lfdGOjt4PEyAjDp/In"
        "yb/VbNbG2KNscTAyNgAa1owAPIL0+Jw9/ld4/O53/XjSuCOCJkMLGsjY0Na1owAPJSXDAKqHjCpamYRRvcTjAXrxDx9ucfas"
        "v2TZ7Kx3V9S8D/pb/dc88Szjtl1L/ifX1fO13FDTn3eP4N5/usFJVLexHxbLzKh38l6AoB/IEZ2VfZtR3fT1U2ptVxqaKUbh"
        "8Mhb/wC6oSMjCl8O3wQb30V7VeprQY6fUFPDeacc5B9nMB8eR+YW8tI+0DobVhZC24/w6qd/JrB3e/o7kVws0kdVNjlIKg0+"
        "lUM8VRGJIpGSMduHMIIPzCmLgHSParq3RTx/B7zPHFneCU95Ef8AlPL5LdWlva3IEcWo7IHHk6ejfj58J/3UDpRFh+lu1rR2"
        "sIwbZeqbvsZMEzu7kHyPP5IiGYIix7U+vtNaPgdLebvS0xH8svBkPwaN0GQqCSVkTS+RzWNHNxOAFztrD2tKdgkp9K2oyOGw"
        "qqw4b8Qwb/UrSOqu1bV+r3O/it6qXxE/8GM8EY/5Qg681Z24aI0k17am7x1lS3/4ej+0fnyJGw+ZWl9W+1fd60Ph07bYbfGd"
        "hNOe8k+nIfuufHTH6qWZCVKWQal1rftWVBnvN0qq13RsjyWj4N5BY+55Kh4lCSgOeoDyXjjuvCeikTIhkk9Ao0aOFoC9AQeg"
        "rzKixgclCdlA8c7dZB2fXx+ntZWu5MdwiOdocfNp2P8AVY3niPopjHFj2vbsWkEKYH0Lttcyqp45GnIcAQVdI3BwCwXs6rv4"
        "jpK2VbX8XHAwkj4LMKeQtO60kV4aqa6WmjvNG6krYRLE76tPmD0KqY3BwUzCpaNxqUxMxO4aS1XpKt0zUF54qigefBMBu30d"
        "5FY+5wIK6JqYYJqeSOobG6ItPEH/AHceq0zW2bTV1uVQ2x6mt0MUbi17J5BwtPkw53C8vPwu90exxvqMa1lYw+cMAAGSti6F"
        "0E+ZsdzvUWGbOhpnDn/mcP7JoDS9hdWTSm50V3rKZ+C2FwLYvI46/HktmYAGFpx+H4/ldly+f5x4Y/SEAAYAwByC8dsMqPkq"
        "ed+BgL0YeUlSv5rC+0rUTbBpS4VhfwubC4N+OFlsmcLQ3tN3z3LTkNAx3jq5QzGfwjc/2HzWg5lmnfUTyTSHL5HFxPmSVLUQ"
        "AI3XmMLJL0KIKFeg7KBFhS5Bh23IqPKEBwIUiUogoAfPmvQVAmA7qY1+OqlA7r3KCqjnLHBwcQRyIO6KmaUQbg1B7Teu7jPU"
        "QU1VTUNPO0ta2GIccQ9HHfPqtWV1xqa+Z1RUzyzyvOXPkcXOJ+JVvmce+Y4+ZCmZUCLiJXhOVD81EghOy8UTsYUJ8lI8yoTu"
        "olDzOykQFIA0yZJGRyCiLcqRNTl24JaR1UCsO6iaFb2Vc1P4ZW8bfMcwqqGpjlGWOygnlSJHZOOiic4v5clCQg85KJp3UJXr"
        "fvIOuPZrvTbnohlG92ZKKV0JHpzH7Fbi7vfZcu+yxexS6iuNokfgVULZox5vYcH9j+y6qYARlaR6HkRLVUtdt6qTwha27fNe"
        "VOi9C1bLU7N1rGGOPhPiijOzpPly+arI1l7QfbdLcJ6jSGmqpzKSMmOuqonbzOHONpH4R1PVc/Nc5mwOykxVDpN3Elx3JJ5q"
        "oAyFAu+ldUXXR94hvFoq309VD1B8Lx1a4dQV2j2Wdp9t7TbCKymxBX0+GVdKTvE7zHm09CuFnO4R5K8aA7Qbl2e6vorxbu8l"
        "bxiKopmn/vERO7fj5eqD6BvdgKncziOVLtN1pb5bae40cnHBOwPb5jPMH1HJVXCrRKFNIwNYTzwFx57SV9Fy1uy3MfxMoYQH"
        "AdHu3P7YXX91qGUlDNPI4MYxpc5x6Ac18/tV3l+otS3K6vdn3qofIM/lzt+2FNp6FpHJDui9ws4ShbuT5r0blDsoc88/VBGg"
        "O6p5qyOHbPE78oVM51RVf+Gw9BzQ2qnuYZSGuBzzA6FejZSoacRDbmeZU5SAUYGVCOajCD3ki8zsQigQ1QwOIdDlRAkjKinH"
        "E0hS4TmNpQRherwHHxXqAd9l4Oai4VCdkELsY2UOCosKE7KQCO5LwHJCiwScBBBwg9MrwUkbH95jDlNa3h6L05yoEI5IThOq"
        "FSPDug2TkmVAzXskvf8AAO0Gy1jn8MZqBE//AEu8P913ZTuD42kbgjIK+c1NM6GaOZh4XscHg+RBXenZrqeLVejbdcYyDJ3Y"
        "ZMPyvA3Vo9DJ6ieOlgknmcGxxtLnOPQBc0do0Vbq+91FykDix47qGMcmx9B81vjU7pbowW2nJ4djM4fsFj505DRjDow4+ZCt"
        "FU1nTjbVWlK7SNzjgqo8R1EYnhd5tPT4g7Kjj+4F0P7S2nYn6Lt12DWskopxHnza8cvqAuco6unjjHHK1UmNShDVOIaVkHZ1"
        "pSqv1c+tYw93AeFriNuPH9gsZq6qJ48D2uXWvYlpCnpOzm0SPiaZappqnu8y8kj9sKYjaYV3ZFV1mkmut9c9xt9Q/LS4/wDC"
        "eevwPVbkGCMjcHyWDVFiZNiKNoAGxWQWSqkpQ231Zw5oxE534h5KZr+kSxDt71AbB2cXWVj+CSaP3dnxf4f6ZXEYC6T9rnUP"
        "DFZ7BG7d7nVUgHkPC39yVzby5KJkeYT5ogKqB+ChcAWkHkQo8qElSKX3NkbuJo2JU9rAFMB2woeHyQMKEhRZxsoSUAc1ECFB"
        "1UTeSCJF7hFGhMLdlIgGC9p6OU9gc7Ytd9FIc18dTjgdhw/KUEwhAF7wuPJjvoU4Hj8LvoVIHkpZUfC/8rvoV5wO/I76FB4o"
        "XDKj4Hfld9E4Hfld9FAkPyBso6eQSNI6jYqJ0byPuO+ip2h8E4PC7hdsRgqRVnYLw4JUZa7H3XfRQlrs/dd9FAgIXhCj4Hfk"
        "dj4FQlrvyu+ikQleKItdn7rvovO7d+V30UCJuy6X9nPVk1r048CJ9TE57oXRtO4kbu0/MHC5qja4/hd9Fun2dLoYqi7WqQYB"
        "MdTHkdR4T/ZWql1LaKZxohLMPtpfHJ8T0XldTtdGcjcdVVWx4fSMd5hS7i9scLj1VolDS/tO3I0XZ1T0YdHxV1Qxha4Aktbu"
        "SPnjdcs9w10bRwjC2R7Qes5dU64lo4C51Da2+6xYBw543e7/AKtvkteRtdwjwu+ipM9imrYGPgADWjHXC7U7GbrDeuzOw1EI"
        "jYWQCnkYzkx8fhI/bPzXGVQx3B90/Rby9lzVUkFZcNNzPIhmAqoA7o8eF2PiMH5Kaz2Ol6anDpOLordrOEutrO4eY6hkjXxv"
        "B3BBV7pGjh3WNa3ucVuhkqZnfZUsTpnfBoyr77HI/bfqObUfaRcnyvDm0gZStxyHC3xY/wCYlYCVVXGrmudwqq6Vru9qZnyu"
        "26uJP91TFrurT9FnPsQ80UYY4/hd9EMbx+B30KCEYQDK9Ebs7Nd9EDXgHLHfHHNAIwgbtsveF5/C76FJHmGNzy123Lbqgp5p"
        "SZe7H4eZQOJKhgieQXua4uduTgqeIH4+47/pKCEBR8Oy9bG9vNrvoV6WvH4XfQoITsii4Hfld9CiD//Z"
    ),
}

page_icon = LOGO if os.path.exists(LOGO) else "🏍️"
st.set_page_config(page_title="MotoJade", page_icon=page_icon, layout="wide")


# ---------------------------------------------------------------
# Design (custom CSS)
# ---------------------------------------------------------------
def inject_css():
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.2rem; max-width: 1100px;}
        .mj-hero {
            background: linear-gradient(135deg, #111111 0%, #2b0000 60%, #7a0000 100%);
            border-radius: 14px; padding: 18px 24px; color: #ffffff;
            border-bottom: 5px solid #e10600;
        }
        .mj-hero h3 {margin: 0 0 4px 0; color: #ffffff; font-size: 1.35rem;}
        .mj-hero p {margin: 0; color: #e9e9e9; font-size: 0.95rem;}
        div[data-testid="stMetric"] {
            background: #ffffff; border: 1px solid #e3e3e3;
            border-left: 6px solid #e10600; border-radius: 10px;
            padding: 12px 16px; box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        }
        div[data-testid="stMetric"] label, div[data-testid="stMetric"] div {color: #111111 !important;}
        button[data-baseweb="tab"] {font-weight: 700; font-size: 1rem;}
        .mj-banner {
            border-radius: 10px; padding: 14px 18px; margin: 14px 0 10px 0;
            font-size: 1.05rem; font-weight: 700;
        }
        .mj-tile {
            background: #ffffff; border: 1px solid #e3e3e3; border-radius: 12px;
            padding: 14px 16px; box-shadow: 0 2px 6px rgba(0,0,0,0.08);
            border-top: 6px solid #cccccc; min-height: 150px;
        }
        .mj-tile .t-title {font-weight: 800; color: #111111; font-size: 1.05rem;}
        .mj-tile .t-badge {
            display: inline-block; border-radius: 999px; padding: 2px 12px;
            font-size: 0.8rem; font-weight: 700; margin: 6px 0;
        }
        .mj-tile .t-main {font-size: 1.25rem; font-weight: 800; color: #111111; margin-top: 4px;}
        .mj-tile .t-sub {font-size: 0.85rem; color: #555555; margin-top: 2px;}
        .mj-name {font-size: 1.4rem; font-weight: 800; margin: 0;}
        .mj-role {
            display: inline-block; background: #111111; color: #ffffff;
            border-left: 4px solid #e10600; padding: 3px 12px; border-radius: 4px;
            font-size: 0.85rem; font-weight: 600; margin: 4px 0 10px 0;
        }
        .mj-avatar {
            width: 100%; aspect-ratio: 1 / 1; border-radius: 12px;
            background: linear-gradient(135deg, #111111, #7a0000);
            color: #ffffff; display: flex; align-items: center;
            justify-content: center; font-size: 3rem; font-weight: 800;
        }
        .mj-footer {text-align: center; color: #888888; font-size: 0.8rem; margin-top: 30px;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def style_status(df):
    """Color the status cells (green / yellow / red) in a table."""
    def color(val):
        bg, fg = STATUS_COLORS.get(val, ("", ""))
        return f"background-color: {bg}; color: {fg}; font-weight: 600;" if bg else ""

    cols = [c for c in ["Oil", "Tires", "Battery", "Overall"] if c in df.columns]
    styler = df.style
    apply_fn = getattr(styler, "map", None) or styler.applymap
    return apply_fn(color, subset=cols)


# ---------------------------------------------------------------
# Data + logic functions
# ---------------------------------------------------------------
@st.cache_data
def load_intervals():
    """Read the service intervals (from each owner's manual) into a table."""
    try:
        return pd.read_csv(INTERVALS_FILE).set_index("model")
    except FileNotFoundError:
        return None


def months_between(start, end):
    """Whole months elapsed from start date to end date."""
    months = (end.year - start.year) * 12 + (end.month - start.month)
    if end.day < start.day:
        months -= 1
    return months


def km_status(current_km, last_km, interval_km):
    """Return (status, km remaining, due-at km) for a part serviced by distance.

    If the last service reading is unknown (None), the next service is the
    next multiple of the interval above the current odometer.
    """
    if pd.isna(interval_km) or interval_km <= 0:
        return "No data", None, None
    if last_km is None:
        due_at = (current_km // interval_km + 1) * interval_km
    else:
        due_at = last_km + interval_km
    remaining = due_at - current_km
    if remaining <= 0:
        return "Overdue", remaining, due_at
    elif remaining <= KM_WARN:
        return "Due Soon", remaining, due_at
    return "OK", remaining, due_at


def month_status(last_date, interval_months, today):
    """Return (status, months remaining) for a part serviced by time."""
    if last_date is None or pd.isna(interval_months) or interval_months <= 0:
        return "No data", None
    remaining = interval_months - months_between(last_date, today)
    if remaining <= 0:
        return "Overdue", remaining
    elif remaining <= MONTH_WARN:
        return "Due Soon", remaining
    return "OK", remaining


def worst(statuses):
    """Pick the most urgent status from a list."""
    return max(statuses, key=lambda s: STATUS_ORDER[s])


def validate(owner, plate, odometer, use_last, last_oil_km, last_tire_km,
             oil_date, battery_date):
    """Return a list of error messages (empty list = all good)."""
    errors = []
    if not owner.strip():
        errors.append("Please enter the owner's name.")
    if not plate.strip():
        errors.append("Please enter the plate number.")
    if odometer < 0:
        errors.append("The odometer cannot be negative.")
    elif odometer == 0:
        errors.append("Please enter the current odometer reading.")
    if use_last:
        if last_oil_km < 0 or last_tire_km < 0:
            errors.append("Service readings cannot be negative.")
        if last_oil_km > odometer:
            errors.append("Last oil change reading is higher than the odometer.")
        if last_tire_km > odometer:
            errors.append("Last tire change reading is higher than the odometer.")
        if oil_date > date.today() or battery_date > date.today():
            errors.append("Service dates cannot be in the future.")
    return errors


def estimate_date(remaining_km, km_per_week, today):
    """Estimate the calendar date when the remaining km will be used up."""
    if remaining_km is None or km_per_week is None or km_per_week <= 0:
        return None
    if remaining_km <= 0:
        return today
    km_per_day = km_per_week / 7
    return today + timedelta(days=int(remaining_km / km_per_day))


def evaluate(model_row, odometer, last_oil_km=None, last_tire_km=None,
             oil_date=None, battery_date=None, km_per_week=0):
    """Compute the status of oil, tires, and battery for one motorcycle."""
    today = date.today()

    # Oil: whichever comes first (distance or time)
    oil_km_s, oil_left, oil_due = km_status(odometer, last_oil_km, model_row["oil_km"])
    oil_mo_s, oil_mo_left = month_status(oil_date, model_row["oil_months"], today)
    tire_s, tire_left, tire_due = km_status(odometer, last_tire_km, model_row["tire_km"])
    batt_s, batt_left = month_status(battery_date, model_row["battery_months"], today)

    oil_status = worst([oil_km_s, oil_mo_s])
    return {
        "Oil": oil_status, "Oil Remaining (km)": oil_left,
        "Oil Due At (km)": oil_due, "Oil Months Left": oil_mo_left,
        "Oil Est. Date": estimate_date(oil_left, km_per_week, today),
        "Tires Est. Date": estimate_date(tire_left, km_per_week, today),
        "Tires": tire_s, "Tires Remaining (km)": tire_left, "Tires Due At (km)": tire_due,
        "Battery": batt_s, "Battery Remaining (months)": batt_left,
        "Overall": worst([oil_status, tire_s, batt_s]),
    }


def km_text(remaining):
    if remaining is None:
        return "No interval data"
    if remaining <= 0:
        return f"Overdue by {abs(remaining):,.0f} km"
    return f"{remaining:,.0f} km left"


def month_text(remaining):
    if remaining is None:
        return "Add install date to check"
    if remaining <= 0:
        return f"Overdue by {abs(remaining)} months"
    return f"{remaining} months left"


def fmt_date(d):
    return d.strftime("%b %d, %Y")


def progress_value(remaining, interval):
    """Fraction (0 to 1) of a service interval already used."""
    if remaining is None or pd.isna(interval) or interval <= 0:
        return None
    used = 1 - remaining / interval
    return min(max(float(used), 0.0), 1.0)


def schedule_table(row):
    """Build a small table of the service intervals for one model."""
    def num(value):
        return None if pd.isna(value) else f"{value:,.0f}"

    def interval(km, months):
        parts = []
        if num(km):
            parts.append(f"{num(km)} km")
        if num(months):
            parts.append(f"{num(months)} months")
        return "Every " + " or ".join(parts) if parts else "No data"

    return pd.DataFrame({
        "Part": ["Engine oil", "Tires", "Battery"],
        "Service interval": [
            interval(row["oil_km"], row["oil_months"]),
            interval(row["tire_km"], None),
            interval(None, row["battery_months"]),
        ],
        "Source": [row["source"]] * 3,
    })


def build_record(owner, plate, model, odometer, result):
    """Turn an evaluation result into one row for the Records table."""
    return {
        "Owner": owner.strip(), "Plate": plate.strip().upper(),
        "Model": model, "Odometer (km)": int(odometer),
        "Oil": result["Oil"], "Oil Remaining (km)": result["Oil Remaining (km)"],
        "Tires": result["Tires"], "Tires Remaining (km)": result["Tires Remaining (km)"],
        "Battery": result["Battery"], "Battery Remaining (months)": result["Battery Remaining (months)"],
        "Overall": result["Overall"], "Checked On": date.today().isoformat(),
    }


def sample_records(intervals):
    """Create 5 demo motorcycles so the Dashboard is easy to show."""
    names = list(intervals.index)
    today = date.today()
    cases = [
        ("Demo Rider 1", "DEMO 001", 0, 8800, {}),
        ("Demo Rider 2", "DEMO 002", 1, 12000, {}),
        ("Demo Rider 3", "DEMO 003", 2, 9000, {
            "last_oil_km": 5000, "last_tire_km": 4000,
            "oil_date": today - timedelta(days=240),
            "battery_date": today - timedelta(days=900)}),
        ("Demo Rider 4", "DEMO 004", 3, 2500, {}),
        ("Demo Rider 5", "DEMO 005", 4, 15000, {
            "last_oil_km": 14000, "last_tire_km": 12000,
            "oil_date": today - timedelta(days=30),
            "battery_date": today - timedelta(days=120)}),
    ]
    records = []
    for owner, plate, index, odometer, extra in cases:
        model = names[index % len(names)]
        result = evaluate(intervals.loc[model], odometer, **extra)
        records.append(build_record(owner, plate, model, odometer, result))
    return records


def tile(title, status, main, sub):
    """Draw one colored status tile (Oil / Tires / Battery)."""
    bg, fg = STATUS_COLORS[status]
    st.markdown(
        f"<div class='mj-tile' style='border-top-color:{fg};'>"
        f"<div class='t-title'>{title}</div>"
        f"<span class='t-badge' style='background:{bg};color:{fg};'>{status}</span>"
        f"<div class='t-main'>{main}</div>"
        f"<div class='t-sub'>{sub}</div></div>",
        unsafe_allow_html=True,
    )


def initials(name):
    parts = [p for p in name.replace(".", "").split() if p]
    return (parts[0][0] + parts[-1][0]).upper()


def show_member(member):
    """Draw one team member card (photo, details, education, skills, hobbies)."""
    with st.container(border=True):
        left, right = st.columns([1, 3])
        with left:
            if member["photo"] in PHOTOS:
                st.image(base64.b64decode(PHOTOS[member["photo"]]), use_container_width=True)
            elif os.path.exists(member["photo"]):
                st.image(member["photo"], use_container_width=True)
            else:
                st.markdown(
                    f"<div class='mj-avatar'>{initials(member['name'])}</div>",
                    unsafe_allow_html=True,
                )
        with right:
            st.markdown(f"<p class='mj-name'>{member['name']}</p>", unsafe_allow_html=True)
            st.markdown(f"<span class='mj-role'>{member['role']}</span>", unsafe_allow_html=True)
            if SHOW_PRIVATE_DETAILS:
                st.markdown(
                    f"**Birthdate:** {member['birthdate']}  \n"
                    f"**Address:** {member['address']}  \n"
                    f"**Civil Status:** {member['civil']}  \n"
                    f"**Religion:** {member['religion']}"
                )
            st.markdown(f"**Hobbies:** {member['hobbies']}")

        with st.expander("Education"):
            for level, years, school in member["education"]:
                st.markdown(f"**{level}** ({years})  \n{school}")
        with st.expander("Skills"):
            for title, detail in member["skills"]:
                st.markdown(f"**{title}**" + (f": {detail}" if detail else ""))


# ---------------------------------------------------------------
# Session state (keeps records while the app is open)
# ---------------------------------------------------------------
if "records" not in st.session_state:
    st.session_state.records = []

inject_css()
intervals = load_intervals()

# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
head_logo, head_text = st.columns([1, 2])
with head_logo:
    if os.path.exists(LOGO):
        st.image(LOGO, use_container_width=True)
    else:
        st.title("MotoJade")
with head_text:
    st.markdown(
        """
        <div class='mj-hero'>
            <h3>Know when your motorcycle needs service</h3>
            <p>Pick your model, enter your odometer, and get your oil, tire,
            and battery schedule based on the owner's manual.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

if intervals is None:
    st.error("intervals.csv was not found. Add it to the same folder as app.py.")
    st.stop()

tab_check, tab_dash, tab_records, tab_team = st.tabs(
    ["Check Motorcycle", "Dashboard", "Records", "About Team"]
)

# ---------------------------------------------------------------
# Tab 1: Check Motorcycle (data entry)
# ---------------------------------------------------------------
with tab_check:
    st.subheader("Check your motorcycle")

    col_a, col_b = st.columns(2)
    owner = col_a.text_input("Owner name")
    plate = col_b.text_input("Plate number")
    col_c, col_d = st.columns(2)
    model = col_c.selectbox("Motorcycle model", list(intervals.index))
    odometer = col_d.number_input("Current odometer (km)", min_value=0, step=100)

    col_e, _ = st.columns(2)
    km_per_week = col_e.number_input("Average riding per week (km)", min_value=0, value=100, step=10)

    with st.expander("View service schedule for this model"):
        st.dataframe(schedule_table(intervals.loc[model]), hide_index=True, use_container_width=True)

    with st.expander("Optional: I know my last service details (more accurate)"):
        use_last = st.checkbox("Use my last service details")
        o1, o2 = st.columns(2)
        last_oil_km = o1.number_input("Odometer at last oil change (km)", min_value=0, step=100)
        oil_date = o2.date_input("Date of last oil change", value=date.today())
        t1, t2 = st.columns(2)
        last_tire_km = t1.number_input("Odometer at last tire change (km)", min_value=0, step=100)
        battery_date = t2.date_input("Date battery was installed", value=date.today())

    if st.button("Check my motorcycle", type="primary"):
        errors = validate(owner, plate, odometer, use_last, last_oil_km,
                          last_tire_km, oil_date, battery_date)
        if errors:
            for message in errors:
                st.error(message)
        else:
            row = intervals.loc[model]
            if use_last:
                result = evaluate(row, odometer, last_oil_km, last_tire_km,
                                  oil_date, battery_date, km_per_week)
            else:
                result = evaluate(row, odometer, km_per_week=km_per_week)

            overall = result["Overall"]
            bg, fg = STATUS_COLORS[overall]
            needs = [p for p in ["Oil", "Tires", "Battery"]
                     if result[p] in ("Overdue", "Due Soon")]
            headline = ("Needs attention: " + ", ".join(needs)) if needs else "Everything looks good"
            st.markdown(
                f"<div class='mj-banner' style='background:{bg};color:{fg};'>"
                f"{plate.strip().upper()} &middot; {model} &middot; {headline}</div>",
                unsafe_allow_html=True,
            )

            t1c, t2c, t3c = st.columns(3)
            with t1c:
                oil_parts = []
                if result["Oil Due At (km)"] is not None:
                    oil_parts.append(f"Due at {result['Oil Due At (km)']:,.0f} km")
                if result["Oil Est. Date"] is not None:
                    oil_parts.append(f"Est. {fmt_date(result['Oil Est. Date'])}")
                if result["Oil Months Left"] is not None:
                    oil_parts.append(month_text(result["Oil Months Left"]))
                tile("Engine Oil", result["Oil"], km_text(result["Oil Remaining (km)"]), " | ".join(oil_parts))
                bar = progress_value(result["Oil Remaining (km)"], row["oil_km"])
                if bar is not None:
                    st.progress(bar, text=f"{bar * 100:.0f}% of oil interval used")
            with t2c:
                tire_parts = []
                if result["Tires Due At (km)"] is not None:
                    tire_parts.append(f"Due at {result['Tires Due At (km)']:,.0f} km")
                if result["Tires Est. Date"] is not None:
                    tire_parts.append(f"Est. {fmt_date(result['Tires Est. Date'])}")
                tile("Tires", result["Tires"], km_text(result["Tires Remaining (km)"]), " | ".join(tire_parts))
                bar = progress_value(result["Tires Remaining (km)"], row["tire_km"])
                if bar is not None:
                    st.progress(bar, text=f"{bar * 100:.0f}% of tire interval used")
            with t3c:
                tile("Battery", result["Battery"], month_text(result["Battery Remaining (months)"]),
                     "Open the optional section above and enter the install date" if result["Battery"] == "No data" else "")
                bar = progress_value(result["Battery Remaining (months)"], row["battery_months"])
                if bar is not None:
                    st.progress(bar, text=f"{bar * 100:.0f}% of battery life used")

            if "PLACEHOLDER" in str(row["source"]).upper():
                st.warning("The intervals for this model are placeholders. "
                           "Replace them with the values in the owner's manual.")
            st.caption(f"Source of intervals: {row['source']}")

            st.session_state.records.append(build_record(owner, plate, model, odometer, result))
            st.success("Saved to Records.")

# ---------------------------------------------------------------
# Tab 2: Dashboard
# ---------------------------------------------------------------
with tab_dash:
    st.subheader("Dashboard")
    if st.button("Load sample data (for demo)"):
        st.session_state.records.extend(sample_records(intervals))
        st.rerun()
    df = pd.DataFrame(st.session_state.records, columns=RECORD_COLUMNS)

    if df.empty:
        st.info("No motorcycles checked yet. Go to the 'Check Motorcycle' tab.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Motorcycles tracked", len(df))
        c2.metric("Overdue", int((df["Overall"] == "Overdue").sum()))
        c3.metric("Due soon", int((df["Overall"] == "Due Soon").sum()))
        c4.metric("OK", int((df["Overall"] == "OK").sum()))

        st.markdown("**Status summary**")
        counts = df["Overall"].value_counts().reindex(
            ["OK", "Due Soon", "Overdue", "No data"], fill_value=0
        )
        st.bar_chart(counts)

        st.markdown("**Most urgent first**")
        priority = df.copy()
        priority["rank"] = priority["Overall"].map(STATUS_ORDER)
        priority = priority.sort_values("rank", ascending=False).drop(columns="rank")
        st.dataframe(style_status(priority), use_container_width=True, hide_index=True)

# ---------------------------------------------------------------
# Tab 3: Records (search, filter, CSV export/import)
# ---------------------------------------------------------------
with tab_records:
    st.subheader("Records")
    df = pd.DataFrame(st.session_state.records, columns=RECORD_COLUMNS)

    f1, f2 = st.columns(2)
    search = f1.text_input("Search owner, plate, or model")
    status_filter = f2.multiselect(
        "Filter by status", ["OK", "Due Soon", "Overdue", "No data"]
    )

    shown = df
    if search.strip():
        text = search.strip().lower()
        mask = (
            shown["Owner"].astype(str).str.lower().str.contains(text, regex=False)
            | shown["Plate"].astype(str).str.lower().str.contains(text, regex=False)
            | shown["Model"].astype(str).str.lower().str.contains(text, regex=False)
        )
        shown = shown[mask]
    if status_filter:
        shown = shown[shown["Overall"].isin(status_filter)]

    if shown.empty:
        st.info("No records to show.")
    else:
        st.dataframe(style_status(shown), use_container_width=True, hide_index=True)

    col_d, col_c = st.columns(2)
    if not df.empty:
        col_d.download_button(
            "Download records (CSV)",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="motojade_records.csv",
            mime="text/csv",
        )
        if col_c.button("Clear all records"):
            st.session_state.records = []
            st.rerun()

    with st.expander("Load saved records from a CSV"):
        uploaded = st.file_uploader("Upload a MotoJade CSV", type="csv")
        if uploaded is not None:
            try:
                loaded = pd.read_csv(uploaded)
                missing = [c for c in RECORD_COLUMNS if c not in loaded.columns]
                if missing:
                    st.error("This CSV is missing columns: " + ", ".join(missing))
                elif st.button("Load these records"):
                    loaded = loaded[RECORD_COLUMNS].astype(object).where(loaded.notna(), None)
                    st.session_state.records.extend(loaded.to_dict("records"))
                    st.success(f"Loaded {len(loaded)} records.")
                    st.rerun()
            except Exception:
                st.error("Could not read that file. Please upload a valid CSV.")

# ---------------------------------------------------------------
# Tab 4: About Team
# ---------------------------------------------------------------
with tab_team:
    st.subheader("About the Team")
    st.write(
        "MotoJade was built for **BES 212: Computer Fundamentals and Programming** "
        "by three Mechanical Engineering students of North Eastern Mindanao "
        "State University - Bislig Campus."
    )
    for member in TEAM:
        show_member(member)

    with st.expander("Supported motorcycles"):
        st.write(", ".join(intervals.index))

st.markdown(
    "<div class='mj-footer'>MotoJade | BES 212 Final Project | NEMSU Bislig Campus</div>",
    unsafe_allow_html=True,
)



