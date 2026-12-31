from django.db import migrations


VIDEOS = [
    ("marathi", "election", "adnn8VATD98", "दादा... नगरीची शान"),
    ("marathi", "election", "7KJTcvKMtlI", "ताई किंगमेकर"),
    ("marathi", "election", "YNdkcz4Snzo", "ताई एक नंबर"),
    ("marathi", "election", "YII85MySftk", "दादा गावची शान । Bhakti Studio"),
    ("marathi", "election", "KKzjsdH9PbE", "ताई गावची शान । Bhakti Studio"),
    ("marathi", "election", "xrsgm7r2jAg", "ताई कार्य करायला आहेत खंबीर"),
    ("marathi", "election", "KMGJXIENtXo", "दादा कार्य करायला आहेत खंबीर"),
    ("marathi", "election", "PUn1nmovfpQ", "जनतेचा नेता ... पावरफुल"),
    ("marathi", "election", "Z4kj-KD8dCI", "कार्यसम्राट... दादा भारी"),
    ("marathi", "election", "E8PxXnS9DEU", "ताई यांचं कार्य महान आहे"),
    ("marathi", "election", "Glum-V1XpiA", "एकच वादा"),
    ("marathi", "election", "p-nXw5ijaM0", "आहे एक नंबर"),
    ("marathi", "election", "10xN8VHz6A0", "एकच राजा"),
    ("marathi", "campaign", "WpRxb9VyZk4", "01 निवडणूक प्रचार गीत | Voice Over Marathi"),
    ("marathi", "campaign", "mj-DaOyBcn0", "02 निवडणूक प्रचार गीत | Voice Over Marathi"),
    ("marathi", "campaign", "vViPPa8BYW0", "03 निवडणूक प्रचार गीत | Voice Over Marathi"),
    ("marathi", "campaign", "j3_oZtMK6cE", "04 निवडणूक प्रचार गीत | Voice Over Marathi"),
    ("marathi", "campaign", "BixYP86_ft0", "05 निवडणूक प्रचार गीत | Voice Over Marathi"),
    ("marathi", "campaign", "xdvuWL17eFY", "06 निवडणूक प्रचार गीत | Voice Over Marathi"),
    ("marathi", "loudspeaker", "Uu3B4x3Aazw", "PCMC । प्रभाग २० । BJP । BHAKTISTUDIO ।"),
    ("marathi", "loudspeaker", "uEAdVEH7cv8", "प्रभाग ४० । मुंबई महानगर पालिका । रिक्षा | Bhakti Studio |"),
    ("marathi", "loudspeaker", "z0bo-3RKLWs", "कळवा पूर्व । NCP । Bhakti Studio |"),
    ("marathi", "loudspeaker", "wyRgwC5LLAY", "नाशिक महानगरपालिका | Bhakti Studioi |"),
    ("marathi", "loudspeaker", "pUN0Ot83Gfg", "स्त्री पुरुष संवाद । चिन्ह कपबशी | BHAKTI STUDIO |"),
    ("marathi", "loudspeaker", "Rh4UBrAiw-I", "NCP- दौंड | BHAKTI STUDIO |"),
    ("marathi", "loudspeaker", "6XCoElaoViY", "काँग्रेस पार्टी - जामखेड नगरपरिषद | Bhakti Studio |"),
    ("marathi", "loudspeaker", "H0jAAbNxB0w", "भारतीय जनता पार्टी - ब्रम्हपुरी नगरपरिषद | Bhakti Studio i |"),
    ("marathi", "loudspeaker", "Sk1rC-9y_6c", "जत नगरपरिषद प्रचार ऑडिओ | Bhakti Studio |"),
    ("marathi", "loudspeaker", "Zclf5YR6JK8", "प्रभाग । वार्ड निहाय प्रचार - महिला पुरुष आवाज | Bhakti Studio |"),
    ("marathi", "loudspeaker", "8UYVOwUAHv0", "संपूर्ण पॅनल प्रचार - पुरुष आवाज | Bhakti Studio |"),
    ("marathi", "loudspeaker", "d-daNxNWwN0", "केलेली कामे महिला - पुरुष आवाज | Bhakti Studio"),
    ("marathi", "loudspeaker", "VIPo2ew1QyU", "विकास आराखडा - पुरुष आवाज | Bhakti Studio |"),
    ("marathi", "loudspeaker", "JR0LmLQ6oxc", "महिला पुरुष संवाद - विकासकामे | Bhakti Studio |"),
    ("marathi", "production", "IeDWsEAgL_s", "01 | Bhakti Studio"),
    ("marathi", "production", "6cWEmRdSKUk", "02 | Bhakti Studio |"),
    ("marathi", "production", "nU-aXzsAZP0", "03 | Bhakti Studio |"),
    ("marathi", "production", "a31tuStOcWQ", "04 | Bhakti Studio |"),
    ("marathi", "production", "Bq2ORyoEfxg", "05 | Bhakti Studio |"),
    ("marathi", "events", "88rnudItsX8", "नवरदेव शोभे एक नंबर | Bhakti Studio |"),
    ("marathi", "events", "ZyVTn32MqcE", "वाढदिवसाचे गाणे | Bhakti Studio |"),
    ("marathi", "events", "2Wxfx3SrpAg", "लग्नाची वरात गाणे | Voice Over Marathi |"),
    ("marathi", "events", "Ar7jruHXX10", "हळदी चे गाणे | Bhakti Studio |"),
    ("marathi", "dialogue", "RMRfPV-UVnA", "संवाद 01 | Bhakti Studio |"),
    ("marathi", "dialogue", "BwKXSJXhDd8", "संवाद 02 | Bhakti Studio |"),
    ("marathi", "dialogue", "hcC5RSVyFyY", "संवाद 03 | Bhakti Studio |"),
    ("marathi", "social", "aUMBf4rldM0", "Ganpati Yenar | Offical Video Song | Keshav Dilse | Bhakti Studio"),
    ("marathi", "social", "202B8ZjvOf4", "Tu Mothya Bapachi Lek me lekaru| Avishkar Vishwasrao | Bhakti Studio |"),
    ("marathi", "social", "V6wBt3sIHY8", "आमदार प्रचार गीत | Bhakti Studio"),
    ("marathi", "social", "w1fAlj_Atg4", "विधान सभा | Voice Over Marathi"),
    ("hindi", "general", "1fug0kSvCko", "Hindi Demo 01 | Bhakti Studio"),
    ("hindi", "general", "m4_Qk8iMRAc", "Hindi Demo 02 | Bhakti Studio"),
    ("hindi", "general", "zKS1FCMI5Ao", "Hindi Demo 03 | Bhakti Studio"),
    ("hindi", "general", "qDWEAZ7YcK0", "Hindi Demo 04 | Bhakti Studio"),
    ("hindi", "general", "pcdCa8BRgfQ", "Hindi Demo 05 | Bhakti Studio"),
    ("hindi", "general", "3_xapjcl2bU", "Hindi Short Demo 06 | Bhakti Studio"),
    ("hindi", "general", "KYp0s0IeO14", "Hindi Short Demo 07 | Bhakti Studio"),
    ("hindi", "general", "y5UCukaFxEI", "Hindi Short Demo 08 | Bhakti Studio"),
]


def seed_videos(apps, schema_editor):
    Demo = apps.get_model("demos", "Demo")
    for language, category, video_id, title in VIDEOS:
        url = f"https://www.youtube.com/watch?v={video_id}"
        Demo.objects.update_or_create(
            video_url=url,
            language=language,
            category=category,
            defaults={"title": title, "is_new": False},
        )


def unseed_videos(apps, schema_editor):
    Demo = apps.get_model("demos", "Demo")
    for language, category, video_id, title in VIDEOS:
        Demo.objects.filter(
            video_url=f"https://www.youtube.com/watch?v={video_id}",
            language=language,
            category=category,
        ).delete()


class Migration(migrations.Migration):
    dependencies = [("demos", "0001_initial")]

    operations = [
        migrations.RunPython(seed_videos, unseed_videos),
    ]
