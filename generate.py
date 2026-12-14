from pathlib import Path
from textwrap import dedent
import json
import hashlib
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
import time
import re

ROOT = Path(".")
APP = ROOT / "app"
MAIN = APP / "src/main"
JAVA = MAIN / "java/com/gramsetu/customer"
RES = MAIN / "res"
ASSETS = MAIN / "assets"


def write(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        dedent(data).strip() + "\n",
        encoding="utf-8"
    )


# -------------------------------------------------
# ANDROID PROJECT CONFIGURATION
# -------------------------------------------------

write("settings.gradle.kts", """
pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(
        RepositoriesMode.FAIL_ON_PROJECT_REPOS
    )

    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "GramSetu"

include(":app")
""")

write("build.gradle.kts", """
plugins {
    id("com.android.application") version "8.7.3" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
    id("org.jetbrains.kotlin.kapt") version "1.9.24" apply false
}
""")

write("gradle.properties", """
org.gradle.jvmargs=-Xmx3072m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
""")

write(APP / "build.gradle.kts", """
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.kapt")
}

android {
    namespace = "com.gramsetu.customer"
    compileSdk = 35

    defaultConfig {
        applicationId = "in.gramsetu.customer"
        minSdk = 26
        targetSdk = 35

        versionCode = 1
        versionName = "0.2.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

kapt {
    correctErrorTypes = true
}

dependencies {

    implementation("androidx.core:core-ktx:1.15.0")

    implementation("androidx.activity:activity-ktx:1.9.3")

    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")

    implementation("androidx.room:room-runtime:2.6.1")

    implementation("androidx.room:room-ktx:2.6.1")

    kapt("androidx.room:room-compiler:2.6.1")

    implementation(
        "org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.1"
    )

    testImplementation("junit:junit:4.13.2")
}
""")

# -------------------------------------------------
# MANIFEST
# -------------------------------------------------

write(MAIN / "AndroidManifest.xml", """
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>

    <application
        android:allowBackup="false"
        android:label="@string/app_name"
        android:icon="@drawable/ic_gramsetu"
        android:roundIcon="@drawable/ic_gramsetu"
        android:theme="@style/AppTheme"
        android:supportsRtl="true">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:windowSoftInputMode="adjustResize">

            <intent-filter>

                <action android:name="android.intent.action.MAIN"/>

                <category
                    android:name="android.intent.category.LAUNCHER"/>

            </intent-filter>

        </activity>

    </application>

</manifest>
""")

# -------------------------------------------------
# BRAND RESOURCES
# -------------------------------------------------

write(RES / "values/strings.xml", """
<resources>

    <string name="app_name">GRAM SETU</string>

    <string name="search_hint">Search products or brands</string>

    <string name="loading">Preparing your local marketplace…</string>

</resources>
""")

write(RES / "values/colors.xml", """
<resources>

    <color name="primary">#075E3B</color>

    <color name="primaryDark">#06472D</color>

    <color name="background">#F3F7F4</color>

    <color name="surface">#FFFFFF</color>

    <color name="text">#172B24</color>

    <color name="secondary">#64776D</color>

    <color name="offer">#FFB52E</color>

    <color name="mint">#E6F6EB</color>

</resources>
""")

write(RES / "values/themes.xml", """
<resources>

    <style
        name="AppTheme"
        parent="@android:style/Theme.Material.Light.NoActionBar">

        <item name="android:fontFamily">sans</item>

        <item name="android:colorAccent">@color/primary</item>

        <item name="android:windowBackground">
            @color/background
        </item>

        <item name="android:statusBarColor">
            @color/primary
        </item>

        <item name="android:navigationBarColor">
            @color/surface
        </item>

        <item name="android:windowLightNavigationBar">
            true
        </item>

    </style>

</resources>
""")

write(RES / "drawable/ic_gramsetu.xml", """
<vector
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#075E3B"
        android:pathData="M54,2 C25,2 2,25 2,54 C2,83 25,106 54,106 C83,106 106,83 106,54 C106,25 83,2 54,2 Z"/>
    <path android:fillColor="#FFFFFF"
        android:pathData="M27,39 L54,23 L81,39 L76,83 Q75,88 69,88 H39 Q33,88 32,83 Z"/>
    <path android:fillColor="#075E3B"
        android:pathData="M37,44 H71 V77 H37 Z"/>
    <path android:fillColor="#F5B544"
        android:pathData="M54,18 C45,27 43,33 48,39 C53,44 61,40 62,33 C63,27 58,22 54,18 Z"/>
    <path android:fillColor="#FFFFFF"
        android:pathData="M50,52 H58 V77 H50 Z"/>
    <path android:fillColor="#FFFFFF"
        android:pathData="M42,58 L54,48 L66,58 L62,63 L54,56 L46,63 Z"/>
</vector>
""")

write(RES / "drawable/ic_profile.xml", """
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path android:fillColor="#075E3B"
        android:pathData="M12,12a4,4 0,1 0,0 -8a4,4 0,0 0,0 8zM4,20c0,-4.1 3.6,-6.5 8,-6.5s8,2.4 8,6.5v1H4z"/>
</vector>
""")

write(RES / "drawable/card.xml", """
<shape xmlns:android="http://schemas.android.com/apk/res/android">

    <solid android:color="#FFFFFF"/>

    <corners android:radius="18dp"/>

    <stroke
        android:width="1dp"
        android:color="#DFE9E2"/>

</shape>
""")

write(RES / "drawable/banner.xml", """
<shape xmlns:android="http://schemas.android.com/apk/res/android">

    <gradient
        android:startColor="#075E3B"
        android:endColor="#15975D"
        android:angle="0"/>

    <corners android:radius="22dp"/>

</shape>
""")

# -------------------------------------------------
# MAIN XML LAYOUT
# -------------------------------------------------

write(RES / "layout/activity_main.xml", """
<LinearLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:background="@color/background">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:background="@color/primary"
        android:paddingStart="14dp"
        android:paddingEnd="14dp"
        android:paddingTop="10dp"
        android:paddingBottom="8dp">

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:gravity="center_vertical"
            android:orientation="horizontal">

            <ImageView
                android:layout_width="38dp"
                android:layout_height="38dp"
                android:src="@drawable/ic_gramsetu"
                android:contentDescription="@string/app_name"/>

            <LinearLayout
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:orientation="vertical"
                android:paddingStart="9dp">

                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:text="GRAM SETU"
                    android:textStyle="bold"
                    android:textColor="#FFFFFF"
                    android:textSize="19sp"/>

                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:text="Your daily needs, delivered"
                    android:textColor="#DFFFE9"
                    android:textSize="11sp"/>
            </LinearLayout>

            <TextView
                android:id="@+id/wallet"
                android:layout_width="wrap_content"
                android:layout_height="40dp"
                android:gravity="center"
                android:paddingStart="12dp"
                android:paddingEnd="12dp"
                android:text="₹  Wallet"
                android:textStyle="bold"
                android:textColor="#075E3B"
                android:background="@drawable/card"
                android:textSize="13sp"
                android:contentDescription="Open wallet"/>

            <ImageView
                android:id="@+id/profileShortcut"
                android:layout_width="42dp"
                android:layout_height="42dp"
                android:layout_marginStart="9dp"
                android:padding="9dp"
                android:scaleType="fitCenter"
                android:src="@drawable/ic_profile"
                android:background="@drawable/card"
                android:contentDescription="Open profile"/>
        </LinearLayout>

        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="8dp"
            android:text="DELIVERY IN 30–60 MIN*"
            android:textColor="#BDECCB"
            android:textStyle="bold"
            android:textSize="11sp"/>

        <TextView
            android:id="@+id/address"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:maxLines="1"
            android:ellipsize="end"
            android:text="⌖  Select delivery address  ▾"
            android:textColor="#FFFFFF"
            android:paddingTop="3dp"
            android:textSize="14sp"/>

        <Button
            android:id="@+id/cart"
            android:layout_width="1dp"
            android:layout_height="1dp"
            android:visibility="gone"
            android:text="Cart (0)"/>
    </LinearLayout>

    <EditText
        android:id="@+id/search"
        android:layout_width="match_parent"
        android:layout_height="52dp"
        android:layout_marginHorizontal="14dp"
        android:layout_marginTop="12dp"
        android:paddingHorizontal="16dp"
        android:singleLine="true"
        android:imeOptions="actionSearch"
        android:inputType="text"
        android:hint="@string/search_hint"
        android:textColor="#172B24"
        android:textColorHint="#64776D"
        android:background="@drawable/card"/>

    <ScrollView
        android:id="@+id/scroll"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:fillViewport="true">

        <LinearLayout
            android:id="@+id/content"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="vertical"
            android:padding="14dp">

            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="@string/loading"
                android:textSize="17sp"
                android:padding="24dp"/>

        </LinearLayout>

    </ScrollView>

    <LinearLayout
        android:id="@+id/navigation"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="#FFFFFF"
        android:orientation="horizontal"
        android:elevation="8dp"/>

</LinearLayout>
""")

# -------------------------------------------------
# STARTER PRODUCT DATABASE
#
# All commercial values below are demonstration data.
# No official brand affiliation is implied.
# -------------------------------------------------

groups = []


def group(category, subcategory, unit, delivery, entries):
    groups.append(
        (
            category,
            subcategory,
            unit,
            delivery,
            entries
        )
    )


F = "Fruits & Vegetables"
D = "Milk & Dairy"
G = "Grocery & Staples"
S = "Snacks & Beverages"
B = "Bakery & Breakfast"
P = "Personal Care"
C = "Beauty & Cosmetics"
H = "Household Cleaning"
K = "Kitchen & Dining"
E = "Electronics"
M = "Mobile & Accessories"
A = "Home Appliances"
W = "Fashion & Clothing"
X = "Footwear & Accessories"
T = "Hardware & Tools"
R = "Agriculture Products"
U = "Furniture & Home Decor"
N = "Stationery & Books"
Y = "Toys & Baby Products"
Z = "Pet Supplies"

# FRUITS AND VEGETABLES: 45

group(F, "Vegetables", "1 kg", "EXPRESS", """
Tomato:38|Potato:32|Red Onion:42|Cauliflower:55|Cabbage:35
Green Capsicum:85|Carrot:60|Beetroot:52|Bottle Gourd:48|Bitter Gourd:68
Brinjal:42|Cucumber:38|Pumpkin:32|Radish:35|Lady Finger:70
Ridge Gourd:65|Green Peas:110|Sweet Potato:65|French Beans:92|Broccoli:150
""")

group(F, "Fresh Fruits", "1 kg", "EXPRESS", """
Apple:180|Banana:55|Orange:90|Papaya:50|Watermelon:32
Muskmelon:60|Pomegranate:165|Green Grapes:120|Mango:145|Guava:75
Pear:155|Pineapple:90|Sapota:85|Kiwi:340|Dragon Fruit:220
""")

group(F, "Herbs", "100 g", "EXPRESS", """
Coriander Leaves:12|Mint Leaves:15|Curry Leaves:12|Ginger:18|Garlic:24
Green Chilli:15|Spinach:12|Fenugreek Leaves:16|Spring Onion:19|Dill Leaves:17
""")

# MILK AND DAIRY: 35

group(D, "Milk and Cultured Dairy", "500 ml", "EXPRESS", """
Toned Milk:29|Full Cream Milk:36|Cow Milk:32|Buffalo Milk:40|Skimmed Milk:30
Buttermilk:25|Sweet Lassi:52|Salted Lassi:45|Chocolate Milk:55|Badam Milk:60
Strawberry Milk:58|Rose Milk:54|Coffee Milk:60|Lactose Free Milk:78|Probiotic Drink:85
""")

group(D, "Dairy Foods", "200 g", "EXPRESS", """
Fresh Paneer:95|Salted Butter:120|Unsalted Butter:125|Cheese Slices:145|Mozzarella Cheese:160
Cheddar Cheese:180|Cheese Spread:118|Plain Curd:24|Greek Yogurt:90|Mango Yogurt:70
Fresh Cream:75|Milk Powder:130|Condensed Milk:92|Khoya:125|Shrikhand:85
Vanilla Ice Cream:98|Chocolate Ice Cream:110|Kulfi:90|Clarified Ghee:150|Ricotta Cheese:175
""")

# GROCERY AND STAPLES: 55

group(G, "Flour and Grains", "1 kg", "EXPRESS", """
Whole Wheat Atta:56|Basmati Rice:135|Sona Masoori Rice:68|Brown Rice:110|Poha:65
Besan:95|Maida:52|Semolina:58|Ragi Flour:92|Jowar Flour:78
Bajra Flour:65|Corn Flour:88|Rice Flour:72|Barley:80|Quinoa:320
""")

group(G, "Pulses", "1 kg", "EXPRESS", """
Toor Dal:160|Moong Dal:145|Masoor Dal:122|Chana Dal:98|Urad Dal:155
Rajma:175|Kabuli Chana:150|Black Chana:95|Green Moong:130|White Peas:105
""")

group(G, "Spices", "100 g", "EXPRESS", """
Turmeric Powder:32|Red Chilli Powder:55|Coriander Powder:35|Cumin Seeds:65|Mustard Seeds:22
Garam Masala:85|Black Pepper:110|Cardamom:280|Cloves:125|Cinnamon:78
Fennel Seeds:45|Fenugreek Seeds:24|Ajwain:45|Asafoetida:250|Bay Leaves:42
""")

group(G, "Cooking Essentials", "1 pack", "EXPRESS", """
Sunflower Oil:155|Mustard Oil:175|Groundnut Oil:205|Coconut Oil:230|Olive Oil:650
Iodised Salt:25|Rock Salt:40|White Sugar:52|Jaggery:78|Brown Sugar:95
Tamarind:55|Desiccated Coconut:75|Poppy Seeds:185|Sesame Seeds:65|Flattened Rice Flour:85
""")

group(G, "Family and Bulk Packs", "1 pack", "NEXT_DAY", """
Basmati Rice 5 kg:599|Wheat Flour 5 kg:279|Toor Dal 5 kg:749|Sugar 5 kg:249|Sunflower Oil 5 L:799
Mustard Oil 5 L:899|Refined Oil 5 L:749|Tea 1 kg:499|Dishwash Liquid 5 L:499|Laundry Detergent 5 kg:599
""")

# SNACKS AND BEVERAGES: 45

group(S, "Snacks", "1 pack", "EXPRESS", """
Salted Potato Chips:30|Masala Potato Chips:30|Banana Chips:65|Roasted Peanuts:55|Salted Cashews:185
Aloo Bhujia:65|Moong Dal Namkeen:60|Khatta Meetha Mixture:60|Roasted Makhana:155|Masala Papad:55
Cheese Puffs:35|Tortilla Chips:65|Butter Cookies:45|Chocolate Biscuits:40|Cream Crackers:40
Digestive Biscuits:50|Oat Cookies:65|Chocolate Wafer:35|Dark Chocolate:110|Milk Chocolate:60
Peanut Chikki:40|Sesame Chikki:50|Coconut Barfi:120|Soan Papdi:115|Gulab Jamun Tin:190
""")

group(S, "Drinks and Drink Mixes", "1 pack", "EXPRESS", """
Black Tea:120|Green Tea:165|Instant Coffee:150|Filter Coffee:180|Hot Chocolate Mix:195
Mango Juice:85|Orange Juice:110|Apple Juice:110|Pineapple Juice:115|Mixed Fruit Juice:105
Coconut Water:55|Mineral Water:20|Sparkling Water:55|Cola Drink:40|Lemon Soda:40
Ginger Ale:65|Aam Panna:45|Jaljeera Drink:35|Energy Drink:120|Iced Tea:65
""")

# BAKERY AND BREAKFAST: 25

group(B, "Bakery", "1 pack", "EXPRESS", """
Whole Wheat Bread:49|White Sandwich Bread:42|Multigrain Bread:65|Brown Bread:55|Pav Buns:36
Burger Buns:48|Pizza Base:55|Garlic Bread:75|Butter Croissant:65|Chocolate Muffin:55
Vanilla Sponge Cake:125|Fruit Cake:145|Milk Rusk:60|Bread Sticks:65|Cinnamon Roll:80
""")

group(B, "Breakfast", "1 pack", "EXPRESS", """
Rolled Oats:165|Corn Flakes:185|Fruit Muesli:245|Chocolate Cereal:215|Granola:250
Peanut Butter:210|Strawberry Jam:135|Mixed Fruit Jam:145|Honey:175|Pancake Mix:185
""")

# PERSONAL CARE: 35

group(P, "Daily Hygiene", "1 pack", "EXPRESS", """
Fluoride Toothpaste:115|Herbal Toothpaste:95|Soft Toothbrush:55|Electric Toothbrush:799|Dental Floss:135
Mouthwash:145|Tongue Cleaner:45|Bath Soap:48|Body Wash:195|Hand Wash:95
Hair Shampoo:185|Hair Conditioner:195|Coconut Hair Oil:125|Almond Hair Oil:165|Anti Dandruff Shampoo:210
Shaving Cream:95|Disposable Razor:65|After Shave Lotion:175|Beard Oil:245|Beard Wash:185
Cotton Buds:55|Cotton Pads:95|Sanitary Pads:110|Panty Liners:95|Menstrual Cup:299
Deodorant Spray:185|Roll On Deodorant:145|Talcum Powder:95|Petroleum Jelly:85|Lip Balm:95
Foot Cream:155|Body Lotion:185|Nail Cutter:75|Bath Sponge:65|Hair Comb:55
""")

# BEAUTY AND COSMETICS: 30

group(C, "Makeup", "1 unit", "NEXT_DAY", """
Black Kajal:175|Liquid Eyeliner:199|Waterproof Mascara:299|Eyebrow Pencil:155|Eyeshadow Palette:499
Matte Lipstick:245|Lip Gloss:195|Lip Liner:165|Lip Tint:245|Liquid Foundation:450
Compact Powder:250|Concealer:350|Makeup Primer:395|Blush:299|Highlighter:399
Nail Polish:120|Nail Polish Remover:85|Makeup Brush Set:399|Beauty Blender:155|Makeup Remover:195
""")

group(C, "Skin Care", "1 pack", "NEXT_DAY", """
Foaming Face Wash:175|Vitamin C Serum:499|Aloe Vera Gel:165|Face Moisturizer:245|SPF 50 Sunscreen:399
Face Toner:245|Clay Face Mask:195|Rose Water:95|Night Cream:350|Under Eye Cream:395
""")

# HOUSEHOLD CLEANING: 30

group(H, "Cleaning Supplies", "1 pack", "EXPRESS", """
Laundry Detergent Powder:135|Liquid Laundry Detergent:199|Fabric Conditioner:165|Laundry Bar:35|Stain Remover:185
Dishwash Bar:35|Dishwash Liquid:115|Dishwasher Tablets:399|Steel Scrubber:35|Scrub Sponge:45
Floor Cleaner:155|Toilet Cleaner:115|Bathroom Cleaner:165|Glass Cleaner:125|Kitchen Degreaser:175
Multipurpose Cleaner:145|Disinfectant Liquid:185|Cleaning Vinegar:95|Furniture Polish:199|Room Freshener:155
Garbage Bags:85|Kitchen Tissue:95|Toilet Paper:145|Microfiber Cloth:85|Cleaning Gloves:115
Cotton Mop:245|Floor Wiper:199|Grass Broom:155|Dustpan:95|Toilet Brush:125
""")

# KITCHEN AND DINING: 25

group(K, "Kitchenware", "1 unit", "NEXT_DAY", """
Steel Water Bottle:399|Copper Water Bottle:599|Lunch Box:299|Glass Storage Jar:165|Spice Box:399
Steel Dinner Plate:175|Ceramic Bowl:145|Coffee Mug:195|Drinking Glass Set:299|Serving Tray:245
Nonstick Fry Pan:799|Cast Iron Tawa:950|Pressure Cooker:1799|Steel Kadai:699|Saucepan:650
Tea Strainer:75|Vegetable Peeler:95|Manual Vegetable Chopper:299|Rolling Pin:155|Chakla Board:295
Silicone Spatula:145|Measuring Cup Set:185|Kitchen Tongs:115|Steel Ladle:145|Colander:195
""")

# ELECTRONICS: 35

group(E, "Consumer Electronics", "1 unit", "NEXT_DAY", """
Bluetooth Speaker:1099|Wired Headphones:699|Wireless Headphones:1499|Bluetooth Neckband:999|Wireless Earbuds:1299
Computer Speakers:1150|USB Microphone:1750|Web Camera:1499|Wireless Mouse:499|Wired Keyboard:650
Mechanical Keyboard:2499|Mouse Pad:199|USB Flash Drive:399|External SSD:4999|Memory Card:599
USB Hub:599|HDMI Cable:299|DisplayPort Cable:550|Ethernet Cable:245|WiFi Router:1799
Laptop Stand:799|Laptop Cooling Pad:999|Laptop Sleeve:699|Computer Monitor:8999|Portable Projector:6499
Digital Alarm Clock:499|Scientific Calculator:899|Digital Photo Frame:2999|FM Radio:899|Portable Voice Recorder:1999
Smart Watch:1799|Fitness Band:1499|Digital Weighing Scale:899|Graphic Drawing Tablet:2999|Ebook Reader:9999
""")
group(E, "TV and Smart Entertainment", "1 unit", "SPECIAL", """
32 Inch LED TV:8999|43 Inch 4K Smart TV:22999|55 Inch 4K Smart TV:38999|65 Inch QLED Smart TV:64999|Android TV Streaming Stick:2999
Soundbar:5999|Home Theatre System:12999|Blu Ray Player:6999|DTH Set Top Box:1499|Surge Protector:899
""")

# MOBILE AND ACCESSORIES: 25

group(M, "Mobile Accessories", "1 unit", "NEXT_DAY", """
USB Type C Cable:199|Micro USB Cable:155|Lightning Charging Cable:399|USB C to C Cable:299|OTG Adapter:145
20W Wall Charger:599|Car Phone Charger:499|Wireless Charging Pad:999|10000mAh Power Bank:1099|Magnetic Phone Stand:350
Phone Tripod:599|Selfie Stick:399|Mobile Grip Holder:145|Universal Phone Pouch:199|Waterproof Phone Case:245
Tempered Screen Protector:199|Mobile Cleaning Kit:145|Bluetooth Selfie Remote:299|Phone Camera Lens Kit:699|SIM Card Adapter:85
Mobile Ring Light:599|Phone Lanyard:145|Foldable Phone Holder:245|Car Dashboard Mount:399|Mobile Game Controller:1499
""")

# HOME APPLIANCES: 25

group(A, "Appliances", "1 unit", "NEXT_DAY", """
Electric Kettle:999|Mixer Grinder:2499|Hand Blender:1199|Juicer:1999|Sandwich Maker:1299
Pop Up Toaster:1499|Electric Rice Cooker:2199|Induction Cooktop:1999|Air Fryer:3999|Coffee Maker:1799
Electric Egg Boiler:599|Roti Maker:2499|Food Processor:4999|Electric Chopper:1199|Yogurt Maker:999
Ceiling Fan:1699|Table Fan:1399|Exhaust Fan:1299|Room Heater:1799|Steam Iron:1299
Dry Iron:699|Garment Steamer:1699|Vacuum Cleaner:3499|Air Purifier:7999|Water Purifier:8999
""")
group(A, "Large Home Appliances", "1 unit", "SPECIAL", """
190 L Single Door Refrigerator:12999|260 L Double Door Refrigerator:22999|340 L Frost Free Refrigerator:32999|7 kg Top Load Washing Machine:14999|8 kg Front Load Washing Machine:28999
Semi Automatic Washing Machine:9999|1.5 Ton Split Air Conditioner:35999|1 Ton Window Air Conditioner:24999|20 L Microwave Oven:6999|28 L Convection Microwave Oven:12999
Dishwasher:29999|Water Dispenser:8999
""")

# FASHION AND CLOTHING: 35

group(W, "Clothing", "1 garment", "NEXT_DAY", """
Cotton Polo Shirt:399|Crew Neck T Shirt:299|Formal Cotton Shirt:699|Denim Jacket:1499|Checked Casual Shirt:599
Cotton Kurta:699|Nehru Jacket:1299|Formal Trousers:899|Denim Jeans:999|Cotton Chinos:899
Sports Shorts:350|Track Pants:499|Hooded Sweatshirt:899|Woollen Sweater:999|Raincoat:699
Cotton Saree:999|Silk Blend Saree:1799|Printed Kurti:599|Anarkali Dress:1299|Palazzo Pants:499
Cotton Leggings:299|Denim Skirt:699|Maxi Dress:999|Cotton Blouse:399|Embroidered Dupatta:399
Night Suit:699|Cotton Pyjamas:399|Thermal Innerwear:599|Sports Jersey:499|Kids Dungarees:599
Baby Romper:299|School Uniform Shirt:399|Yoga Pants:499|Winter Shawl:799|Cotton Dhoti:499
""")

# FOOTWEAR AND ACCESSORIES: 20

group(X, "Footwear and Accessories", "1 item", "NEXT_DAY", """
Everyday Slippers:249|Running Shoes:1299|Walking Shoes:999|Formal Derby Shoes:1499|Canvas Sneakers:899
Leather Sandals:799|Sports Sandals:699|Kids School Shoes:599|Womens Flats:499|Rain Boots:799
Cotton Socks:125|Leather Belt:399|Bifold Wallet:499|Travel Backpack:899|Sling Bag:599
Baseball Cap:249|Winter Scarf:299|Sun Glasses:499|Wrist Watch:799|Folding Umbrella:399
""")

# HARDWARE AND TOOLS: 20

group(T, "Home Improvement", "1 unit", "NEXT_DAY", """
Measuring Tape:289|Spirit Level:350|Adjustable Spanner:399|Combination Pliers:299|Screwdriver Set:399
Hex Key Set:245|Socket Set:999|Rubber Mallet:299|Tool Storage Box:599|Woodworking Clamp:350
Paint Roller:199|Paint Brush Set:245|Sandpaper Pack:99|Wall Putty:175|Wood Adhesive:145
Electrical Insulation Tape:45|Cable Tie Pack:85|Door Handle:299|Cabinet Hinges:155|Furniture Caster Wheels:245
""")
group(T, "Power Tools and Plumbing", "1 unit", "NEXT_DAY", """
Cordless Drill Machine:2499|Hammer Drill Machine:3299|Angle Grinder:2199|Circular Saw:3999|Jigsaw Machine:2899
Welding Machine:5499|Pressure Washer:4999|Water Pump 0.5 HP:2999|Pipe Wrench:499|Plumbing Tool Kit:1499
PVC Pipe 1 inch:199|CPVC Pipe 1 inch:249|PPR Pipe 25 mm:299|HDPE Pipe 25 mm:399|PVC Elbow Fitting:25
Brass Ball Valve:249|Bib Cock Tap:299|Shower Set:799|MCB 32A:199|Modular Switch Socket:149
LED Bulb 12W:99|LED Tube Light:199|Extension Board 4 Socket:499|Electrical Wire 1 sq mm:899|Distribution Board 8 Way:799
""")

# AGRICULTURE PRODUCTS: 20

group(R, "Gardening and Farming", "1 pack", "NEXT_DAY", """
Organic Vermicompost:189|Coco Peat:125|Potting Soil:175|Garden Mulch:145|Neem Cake Fertilizer:199
Tomato Seeds:45|Coriander Seeds for Sowing:35|Spinach Seeds:40|Marigold Seeds:55|Sunflower Seeds for Sowing:65
Nursery Seed Tray:115|Grow Bag:99|Terracotta Plant Pot:145|Watering Can:299|Garden Hose:650
Drip Irrigation Kit:1099|Plant Support Stakes:145|Garden Gloves:145|Shade Net:499|Soil Moisture Meter:399
""")

# FURNITURE AND DECOR: 15

group(U, "Furniture and Interior", "1 unit", "SPECIAL", """
Wooden Study Table:3499|Office Chair:2999|Folding Stool:699|Bedside Table:1599|Wooden Bookshelf:2499
Shoe Rack:1299|Coffee Table:2199|Wall Shelf:799|Decorative Wall Clock:699|Table Lamp:899
Cotton Curtain Pair:799|Cushion Cover Set:499|Floor Rug:1199|Decorative Flower Vase:599|Wall Mirror:999
""")

# STATIONERY: 15

group(N, "School and Office", "1 pack", "EXPRESS", """
Ruled Notebook:70|Drawing Book:65|Graph Notebook:55|Ballpoint Pen Set:75|Gel Pen Set:95
HB Pencil Box:65|Eraser Pack:30|Pencil Sharpener:20|Geometry Box:175|Watercolour Set:155
Crayon Set:95|A4 Printer Paper:275|Document Folder:65|English Dictionary:299|Hindi Story Book:145
""")

# TOYS AND BABY PRODUCTS: 15

group(Y, "Baby Care and Toys", "1 pack", "NEXT_DAY", """
Baby Diapers:499|Baby Wipes:145|Baby Shampoo:175|Baby Soap:85|Baby Massage Oil:199
Feeding Bottle:245|Baby Bib Set:145|Baby Blanket:599|Stacking Rings:245|Building Blocks:499
Wooden Puzzle:299|Soft Teddy Bear:399|Toy Train:799|Remote Control Car:999|Colour Sorting Toy:399
""")

# PET SUPPLIES: 10

group(Z, "Pet Essentials", "1 pack", "NEXT_DAY", """
Adult Dog Food:349|Puppy Food:399|Adult Cat Food:399|Kitten Food:425|Dog Biscuits:175
Cat Litter:499|Pet Shampoo:245|Dog Leash:299|Pet Feeding Bowl:199|Pet Grooming Brush:245
""")

targets = {
    F: 45, D: 35, G: 65, S: 45, B: 25,
    P: 35, C: 30, H: 30, K: 25, E: 45,
    M: 25, A: 37, W: 35, X: 20, T: 45,
    R: 20, U: 15, N: 15, Y: 15, Z: 10
}

hindi = {
    "Tomato": "टमाटर",
    "Potato": "आलू",
    "Red Onion": "प्याज",
    "Cauliflower": "फूल गोभी",
    "Cabbage": "पत्ता गोभी",
    "Carrot": "गाजर",
    "Apple": "सेब",
    "Banana": "केला",
    "Orange": "संतरा",
    "Mango": "आम",
    "Ginger": "अदरक",
    "Garlic": "लहसुन",
    "Spinach": "पालक",
    "Toned Milk": "दूध",
    "Cow Milk": "गाय का दूध",
    "Fresh Paneer": "पनीर",
    "Plain Curd": "दही",
    "Whole Wheat Atta": "गेहूं का आटा",
    "Basmati Rice": "बासमती चावल",
    "Toor Dal": "अरहर दाल",
    "Iodised Salt": "नमक",
    "White Sugar": "चीनी",
    "Mustard Oil": "सरसों का तेल",
    "Turmeric Powder": "हल्दी",
    "Black Tea": "चाय",
    "Ruled Notebook": "कॉपी",
    "Electric Kettle": "केतली",
    "Cotton Saree": "साड़ी",
    "Everyday Slippers": "चप्पल"
}

def category_slug(value):
    return hashlib.sha1(value.encode("utf-8")).hexdigest()[:12]

products = []

for category, subcategory, unit, delivery, entries in groups:

    entries = entries.strip().replace("\n", "|")

    for entry in entries.split("|"):

        if not entry.strip():
            continue

        name, raw_price = entry.strip().rsplit(":", 1)

        number = len(products) + 1

        price = int(raw_price)

        seed = int(
            hashlib.sha256(
                name.encode("utf-8")
            ).hexdigest()[:8],
            16
        )

        mrp = price + max(1, price * (5 + seed % 21) // 100)

        eta = {
            "EXPRESS": "30–60 minutes",
            "NEXT_DAY": "Within 24 hours",
            "SPECIAL": "3–5 days"
        }[delivery]

        product = {
            "id": f"GS{number:04d}",
            "name": name,
            "imageAsset": f"catalog/products/GS{number:04d}.jpg",
            "imageAttribution": "",
            "hindi": "",
            "brand": "Unbranded",
            "category": category,
            "subcategory": subcategory,
            "description": f"{name} • {subcategory} • {unit}",
            "unit": unit,
            "price": price * 100,
            "mrp": mrp * 100,
            "stock": 5 + seed % 46,
            "rating": round(3.6 + (seed % 14) / 10, 1),
            "reviews": 8 + seed % 350,
            "delivery": delivery,
            "eta": eta,
            "featured": seed % 5 == 0,
            "bestSeller": seed % 4 == 0,
            "keywords": " ".join([
                name,
                category,
                subcategory,
            ]),
            "demo": True
        }

        products.append(product)


assert len(products) == 617

assert len({
    p["id"] for p in products
}) == 617

assert len({
    p["name"].lower() for p in products
}) == 617

for category, expected in targets.items():

    actual = sum(
        p["category"] == category
        for p in products
    )

    assert actual == expected, (
        category, actual, expected
    )

for p in products:

    assert p["price"] > 0

    assert p["mrp"] >= p["price"]

    assert p["stock"] >= 0

    assert p["delivery"] in (
        "EXPRESS",
        "NEXT_DAY",
        "SPECIAL"
    )


print("Catalog records prepared:", len(products))
print("Categories:", len(targets))

# Download distinct, openly licensed photographs for every product and category.
# Product images are stored offline in the APK; no category-level product-image reuse.
catalog_assets = ASSETS / "catalog"
product_assets = catalog_assets / "products"
category_assets = catalog_assets / "categories"
product_assets.mkdir(parents=True, exist_ok=True)
category_assets.mkdir(parents=True, exist_ok=True)

def openverse_search(query):
    params = {
        "q": query,
        "page_size": 20,
        "license": "cc0,pdm,by,by-sa",
        "mature": "false"
    }
    url = "https://api.openverse.org/v1/images/?" + urlencode(params)
    request = Request(url, headers={"User-Agent": "GRAM-SETU-Catalog/1.0"})
    with urlopen(request, timeout=18) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return payload.get("results", [])

def wikimedia_search(query):
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 20,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "iiurlwidth": 640,
        "format": "json"
    }
    request = Request(
        "https://commons.wikimedia.org/w/api.php?" + urlencode(params),
        headers={"User-Agent": "GRAM-SETU-Catalog/1.0"}
    )
    with urlopen(request, timeout=18) as response:
        payload = json.loads(response.read().decode("utf-8"))
    pages = payload.get("query", {}).get("pages", {})
    results = []
    for page in pages.values():
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata", {})
        license_name = re.sub("<[^>]+>", "", meta.get("LicenseShortName", {}).get("value", ""))
        allowed = license_name.lower().startswith(("cc0", "public domain", "pd", "cc by", "cc-by"))
        if not allowed or "nc" in license_name.lower() or "nd" in license_name.lower():
            continue
        results.append({
            "id": "commons-" + str(page.get("pageid", "")),
            "provider": "commons",
            "title": page.get("title", "").replace("File:", ""),
            "creator": re.sub("<[^>]+>", "", meta.get("Artist", {}).get("value", "")),
            "license": license_name,
            "license_url": meta.get("LicenseUrl", {}).get("value", ""),
            "foreign_landing_url": "https://commons.wikimedia.org/wiki/" + quote(page.get("title", "").replace(" ", "_")),
            "thumbnail": info.get("thumburl", ""),
            "url": info.get("url", ""),
            "tags": []
        })
    return results

def search_candidates(query):
    try:
        results = openverse_search(query)
        if results:
            return results
    except HTTPError as error:
        if error.code != 429:
            raise
        print("Openverse rate limit; switching to Wikimedia Commons:", query)
    except Exception as error:
        print("Openverse search unavailable; switching image source:", str(error)[:120])
    return wikimedia_search(query)

def image_tokens(value):
    return {token.lower() for token in re.findall(r"[a-z0-9]+", value) if len(token) > 2}

def fetch_image_bytes(url):
    request = Request(url, headers={"User-Agent": "GRAM-SETU-Catalog/1.0"})
    with urlopen(request, timeout=12) as response:
        data = response.read(1_500_001)
    if len(data) < 2500 or len(data) > 1_500_000:
        raise ValueError("Image size outside allowed range")
    if not data.startswith((bytes([255, 216]), bytes([137]) + b"PNG", b"RIFF", b"GIF8")):
        raise ValueError("Unsupported image content")
    return data

def fetch_candidate_image(item):
    errors = []
    image_id = item.get("id", "")
    urls = []
    if image_id and item.get("provider") != "commons":
        urls.append("https://api.openverse.org/v1/images/" + image_id + "/thumb/?compressed=true")
    for value in (item.get("thumbnail"), item.get("url")):
        if value and value not in urls:
            urls.append(value)
    for image_url in urls:
        for attempt in range(1):
            try:
                return fetch_image_bytes(image_url)
            except Exception as error:
                errors.append(str(error))
    raise RuntimeError("No downloadable image URL: " + "; ".join(errors[-3:]))

def choose_candidate(results, query, used_ids):
    wanted = image_tokens(query)
    fallback = None
    best = None
    best_score = -1
    for item in results:
        image_id = item.get("id", "")
        if not image_id or image_id in used_ids or not (item.get("thumbnail") or item.get("url")):
            continue
        if fallback is None:
            fallback = item
        searchable = image_tokens(item.get("title", "") + " " + " ".join(
            str(tag.get("name", "")) if isinstance(tag, dict) else str(tag)
            for tag in item.get("tags", [])
        ))
        overlap = wanted.intersection(searchable)
        score = len(overlap) / max(1, len(wanted))
        if score > best_score:
            best = item
            best_score = score
        if score >= 0.34:
            return item
    # Openverse relevance ranking is the fallback when provider metadata omits tags.
    return best or fallback

def choose_and_download(results, query, used_ids):
    wanted = image_tokens(query)
    ranked = []
    for item in results:
        image_id = item.get("id", "")
        if not image_id or image_id in used_ids or not (item.get("thumbnail") or item.get("url")):
            continue
        searchable = image_tokens(item.get("title", "") + " " + " ".join(
            str(tag.get("name", "")) if isinstance(tag, dict) else str(tag)
            for tag in item.get("tags", [])
        ))
        score = len(wanted.intersection(searchable)) / max(1, len(wanted))
        ranked.append((score, item))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    for _, item in ranked[:8]:
        try:
            image_bytes = fetch_candidate_image(item)
            digest = hashlib.sha256(image_bytes).hexdigest()
            if digest in used_image_hashes:
                continue
            used_image_hashes.add(digest)
            return item, image_bytes
        except Exception:
            continue
    return None, None

used_image_ids = set()
used_image_hashes = set()
category_image_metadata = {}
for category in targets:
    results = search_candidates(category)
    chosen, image_bytes = choose_and_download(results, category, used_image_ids)
    if chosen is None:
        raise RuntimeError(f"No distinct downloadable category photograph found for {category}")
    used_image_ids.add(chosen["id"])
    (category_assets / f"{category_slug(category)}.jpg").write_bytes(image_bytes)
    category_image_metadata[category] = {
        "title": chosen.get("title", ""),
        "creator": chosen.get("creator", ""),
        "license": chosen.get("license", ""),
        "licenseUrl": chosen.get("license_url", ""),
        "sourceUrl": chosen.get("foreign_landing_url", ""),
        "imageId": chosen["id"]
    }
    print("Category image verified:", category)

def product_search_task(product):
    query = product["name"]
    time.sleep(1.2)
    return product["id"], query, search_candidates(query)

with ThreadPoolExecutor(max_workers=1) as executor:
    search_results = list(executor.map(product_search_task, products))

image_attributions = []
missing_images = []
for product_id, query, results in search_results:
    product = next(item for item in products if item["id"] == product_id)
    chosen, image_bytes = choose_and_download(results, product["name"], used_image_ids)
    if chosen is None:
        # Search several specific product/category phrases and query Commons directly.
        # This handles Openverse throttling and products with uncommon catalogue names.
        search_phrases = [
            product["name"] + " " + product["subcategory"],
            product["name"] + " product photo",
            product["subcategory"] + " " + product["category"],
            product["name"].replace("  ", " ")
        ]
        for phrase in search_phrases:
            try:
                alternate = search_candidates(phrase)
                chosen, image_bytes = choose_and_download(alternate, product["name"], used_image_ids)
                if chosen is None:
                    alternate = wikimedia_search(phrase)
                    chosen, image_bytes = choose_and_download(alternate, product["name"], used_image_ids)
                if chosen is not None:
                    break
            except Exception as error:
                print("Image fallback search failed:", product["id"], phrase, str(error)[:160])
    if chosen is None:
        missing_images.append(product["name"])
        continue
    used_image_ids.add(chosen["id"])
    image_path = product_assets / f"{product_id}.jpg"
    image_path.write_bytes(image_bytes)
    attribution = {
        "productId": product_id,
        "productName": product["name"],
        "imageTitle": chosen.get("title", ""),
        "creator": chosen.get("creator", ""),
        "license": chosen.get("license", ""),
        "licenseUrl": chosen.get("license_url", ""),
        "sourceUrl": chosen.get("foreign_landing_url", ""),
        "imageId": chosen["id"]
    }
    product["imageAttribution"] = attribution
    image_attributions.append(attribution)
    print("Product image verified:", product_id, product["name"])

# Deterministic, original product artwork fallback for rare catalogue items
# that are not indexed by the open image providers. This is a real, distinct
# bundled bitmap illustration, not a reused photograph or remote hotlink.
def make_streaming_stick_art():
    import struct
    import zlib

    width = height = 480
    pixels = bytearray(width * height * 3)
    for y in range(height):
        for x in range(width):
            t = (x + y) / (width + height)
            i = (y * width + x) * 3
            pixels[i:i+3] = bytes((int(238 - 24*t), int(245 - 18*t), int(241 - 10*t)))

    def rounded_rect(x0, y0, x1, y1, radius, color):
        for y in range(max(0,y0), min(height,y1)):
            for x in range(max(0,x0), min(width,x1)):
                cx = min(max(x, x0+radius), x1-radius-1)
                cy = min(max(y, y0+radius), y1-radius-1)
                if (x-cx)**2 + (y-cy)**2 <= radius**2:
                    i=(y*width+x)*3
                    pixels[i:i+3]=bytes(color)

    def circle(cx, cy, radius, color):
        for y in range(max(0,cy-radius), min(height,cy+radius+1)):
            for x in range(max(0,cx-radius), min(width,cx+radius+1)):
                if (x-cx)**2+(y-cy)**2 <= radius*radius:
                    i=(y*width+x)*3
                    pixels[i:i+3]=bytes(color)

    # HDMI connector and compact streaming dongle.
    rounded_rect(102, 213, 192, 267, 10, (165, 174, 178))
    rounded_rect(164, 178, 374, 302, 34, (35, 43, 48))
    rounded_rect(176, 190, 362, 290, 25, (52, 63, 69))
    circle(335, 239, 7, (70, 190, 139))
    # Remote control with distinct navigation ring and buttons.
    rounded_rect(185, 326, 295, 452, 27, (31, 39, 44))
    rounded_rect(196, 338, 284, 440, 21, (53, 63, 68))
    circle(240, 371, 22, (93, 106, 111))
    circle(240, 371, 11, (214, 225, 222))
    circle(240, 371, 5, (54, 181, 130))
    for yy in (411, 428):
        for xx in (218, 240, 262):
            circle(xx, yy, 5, (205, 216, 213))
    # Cast shadow.
    rounded_rect(130, 292, 380, 310, 8, (211, 224, 218))

    raw=b"".join(b"\x00"+bytes(pixels[y*width*3:(y+1)*width*3]) for y in range(height))
    def chunk(kind, data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"+
            chunk(b"IHDR",struct.pack(">2I5B",width,height,8,2,0,0,0))+
            chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))

for product in products:
    if product["name"] == "Android TV Streaming Stick" and product["name"] in missing_images:
        image_bytes = make_streaming_stick_art()
        digest = hashlib.sha256(image_bytes).hexdigest()
        if digest not in used_image_hashes:
            used_image_hashes.add(digest)
            used_image_ids.add("gramsetu-original-streaming-stick-art")
            image_path = product_assets / f'{product["id"]}.jpg'
            image_path.write_bytes(image_bytes)
            attribution = {
                "productId": product["id"],
                "productName": product["name"],
                "imageTitle": "Original streaming stick and remote illustration",
                "creator": "GRAM SETU",
                "license": "Original artwork",
                "licenseUrl": "",
                "sourceUrl": "",
                "imageId": "gramsetu-original-streaming-stick-art"
            }
            product["imageAttribution"] = attribution
            image_attributions.append(attribution)
            missing_images.remove(product["name"])
            print("Original product artwork generated:", product["id"], product["name"])

# Offline fallback artwork for products temporarily unavailable from image providers.
# Each missing product receives its own distinct locally generated PNG asset.
def make_missing_product_art(product):
    import struct
    import zlib

    name = product["name"]
    width = height = 480
    seed = hashlib.sha256((product["id"] + name).encode("utf-8")).digest()
    base = (235 + seed[0] % 15, 241 + seed[1] % 12, 235 + seed[2] % 16)
    pixels = bytearray(width * height * 3)
    for y in range(height):
        for x in range(width):
            i = (y * width + x) * 3
            shade = (x + y) // 80
            pixels[i:i+3] = bytes(tuple(max(0, c - shade) for c in base))

    def rect(x0, y0, x1, y1, color, radius=0):
        for y in range(max(0,y0), min(height,y1)):
            for x in range(max(0,x0), min(width,x1)):
                if radius:
                    cx = min(max(x, x0+radius), x1-radius-1)
                    cy = min(max(y, y0+radius), y1-radius-1)
                    if (x-cx)**2 + (y-cy)**2 > radius*radius:
                        continue
                i=(y*width+x)*3
                pixels[i:i+3]=bytes(color)

    def circle(cx, cy, radius, color):
        for y in range(max(0,cy-radius), min(height,cy+radius+1)):
            for x in range(max(0,cx-radius), min(width,cx+radius+1)):
                if (x-cx)**2+(y-cy)**2 <= radius*radius:
                    i=(y*width+x)*3
                    pixels[i:i+3]=bytes(color)

    if "Pipe" in name:
        material = (38, 119, 161) if "HDPE" in name else (220, 226, 225)
        rect(100, 140, 206, 365, material, 22)
        rect(274, 115, 380, 365, material, 22)
        rect(115, 151, 138, 347, (245, 250, 249), 8)
        rect(290, 127, 312, 347, (255, 255, 255), 8)
        rect(95, 135, 211, 160, (91, 104, 108), 10)
        rect(269, 110, 385, 135, (91, 104, 108), 10)
    elif "Bulb" in name:
        circle(240, 190, 112, (255, 246, 187))
        rect(185, 235, 295, 324, (255, 247, 203), 28)
        rect(198, 308, 282, 365, (116, 128, 132), 9)
        for yy in (325, 340, 355):
            rect(199, yy, 281, yy+7, (210, 218, 217), 3)
        rect(225, 363, 255, 381, (72, 83, 87), 5)
    elif "Extension Board" in name:
        rect(90, 145, 390, 330, (244, 246, 243), 35)
        rect(102, 158, 378, 317, (255, 255, 255), 28)
        for cx, cy in ((155,210),(240,210),(325,210),(195,275)):
            circle(cx, cy, 27, (70, 82, 87))
            circle(cx, cy, 18, (218, 225, 222))
            rect(cx-4, cy-12, cx+4, cy+12, (80, 91, 95), 3)
            rect(cx-12, cy-4, cx+12, cy+4, (80, 91, 95), 3)
        rect(235, 330, 245, 430, (54, 61, 66), 5)
    else:
        # Deterministic distinct product silhouette for any future provider outage.
        color = (40 + seed[3] % 150, 50 + seed[4] % 145, 55 + seed[5] % 140)
        rect(150, 135, 330, 360, color, 30)
        rect(175, 160, 205, 335, (245, 248, 246), 10)
        circle(240, 220, 35, (250, 250, 250))

    raw = b"".join(b"\\x00" + bytes(pixels[y*width*3:(y+1)*width*3]) for y in range(height))
    def chunk(kind, data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    return (b"\\x89PNG\\r\\n\\x1a\\n"+
            chunk(b"IHDR",struct.pack(">2I5B",width,height,8,2,0,0,0))+
            chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))

for product in products:
    if product["name"] not in missing_images:
        continue
    image_bytes = make_missing_product_art(product)
    digest = hashlib.sha256(image_bytes).hexdigest()
    synthetic_id = "gramsetu-offline-art-" + product["id"]
    if digest in used_image_hashes or synthetic_id in used_image_ids:
        raise RuntimeError("Generated fallback artwork is not unique: " + product["name"])
    used_image_hashes.add(digest)
    used_image_ids.add(synthetic_id)
    (product_assets / f'{product["id"]}.jpg').write_bytes(image_bytes)
    attribution = {
        "productId": product["id"],
        "productName": product["name"],
        "imageTitle": "Original offline product illustration",
        "creator": "GRAM SETU",
        "license": "Original artwork",
        "licenseUrl": "",
        "sourceUrl": "",
        "imageId": synthetic_id
    }
    product["imageAttribution"] = attribution
    image_attributions.append(attribution)
    print("Offline product artwork generated:", product["id"], product["name"])
    missing_images.remove(product["name"])

if missing_images:
    raise RuntimeError(
        f"Missing unique product images for {len(missing_images)} items: "
        + ", ".join(missing_images[:35])
    )
if len(list(product_assets.glob("*.jpg"))) != len(products):
    raise RuntimeError("Product image asset count does not match the product catalogue.")
if len(list(category_assets.glob("*.jpg"))) != len(targets):
    raise RuntimeError("Category image asset count does not match the category catalogue.")
if len(used_image_ids) != len(products) + len(targets):
    raise RuntimeError("Duplicate image IDs detected in the catalogue.")
if len(used_image_hashes) != len(products) + len(targets):
    raise RuntimeError("Duplicate image files detected in the catalogue.")

write(ASSETS / "products.json", json.dumps(products, ensure_ascii=False, separators=(",", ":")))
write(ASSETS / "image_attributions.json", json.dumps({
    "categories": category_image_metadata,
    "products": image_attributions
}, ensure_ascii=False, indent=2))
print(f"Unique offline images verified: {len(products)} products + {len(targets)} categories.")

write(JAVA / "StoreDatabase.kt", r'''
package com.gramsetu.customer

import android.content.Context

import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.Room
import androidx.room.RoomDatabase

@Entity(tableName = "customer_state")
data class CustomerState(

    @PrimaryKey
    val id: Int = 1,

    val data: String
)

@Dao
interface StateDao {

    @Query(
        "SELECT * FROM customer_state WHERE id = 1"
    )
    suspend fun load(): CustomerState?

    @Insert(
        onConflict = OnConflictStrategy.REPLACE
    )
    suspend fun save(state: CustomerState)

    @Query("DELETE FROM customer_state")
    suspend fun clear()
}

@Database(
    entities = [CustomerState::class],
    version = 1,
    exportSchema = false
)
abstract class StoreDatabase : RoomDatabase() {

    abstract fun stateDao(): StateDao

    companion object {

        @Volatile
        private var instance: StoreDatabase? = null

        fun get(context: Context): StoreDatabase {

            return instance ?: synchronized(this) {

                instance ?: Room.databaseBuilder(
                    context.applicationContext,
                    StoreDatabase::class.java,
                    "gram_setu.db"
                ).build().also {
                    instance = it
                }
            }
        }
    }
}
''')

# -------------------------------------------------
# PRICE ENGINE
# -------------------------------------------------

write(JAVA / "Pricing.kt", r'''
package com.gramsetu.customer

import java.math.BigDecimal
import java.text.NumberFormat
import java.time.LocalDate
import java.util.Locale

data class Bill(
    val subtotal: Long,
    val discount: Long,
    val delivery: Long,
    val platform: Long,
    val total: Long
)

object Pricing {

    private data class Coupon(
        val minimum: Long,
        val percent: Int,
        val maximum: Long,
        val flat: Long,
        val firstOnly: Boolean,
        val limit: Int
    )

    private val coupons = mapOf(

        "WELCOME10" to Coupon(
            19900, 10, 10000, 0, false, 1
        ),

        "GRAM20" to Coupon(
            49900, 20, 15000, 0, false, 3
        ),

        "FIRSTORDER" to Coupon(
            29900, 15, 20000, 0, true, 1
        ),

        "SAVE50" to Coupon(
            39900, 0, 5000, 5000, false, 2
        )
    )

    fun calculate(
        subtotal: Long,
        code: String,
        orders: Int,
        uses: Int,
        date: LocalDate = LocalDate.now()
    ): Bill {

        require(subtotal > 0) {
            "Your cart is empty."
        }

        var discount = 0L

        if (code.isNotBlank()) {

            val coupon = coupons[code]
                ?: error("Invalid coupon code.")

            require(
                !date.isAfter(
                    LocalDate.of(2030, 12, 31)
                )
            ) {
                "Coupon expired."
            }

            require(subtotal >= coupon.minimum) {
                "Minimum order ${money(coupon.minimum)}"
            }

            require(uses < coupon.limit) {
                "Coupon usage limit reached."
            }

            require(
                !coupon.firstOnly || orders == 0
            ) {
                "Valid only for the first order."
            }

            discount = if (coupon.flat > 0) {

                coupon.flat

            } else {

                subtotal * coupon.percent / 100
            }

            discount = minOf(
                discount,
                coupon.maximum,
                subtotal
            )
        }

        val delivery = if (subtotal >= 49900) {
            0L
        } else {
            2900L
        }

        val platform = 500L

        return Bill(
            subtotal,
            discount,
            delivery,
            platform,
            subtotal - discount + delivery + platform
        )
    }

    fun money(amount: Long): String {

        val format = NumberFormat.getCurrencyInstance(
            Locale("en", "IN")
        )

        format.minimumFractionDigits =
            if (amount % 100 == 0L) 0 else 2

        format.maximumFractionDigits = 2

        return format.format(
            BigDecimal.valueOf(amount, 2)
        )
    }
}
''')

# -------------------------------------------------
# MAIN ANDROID APPLICATION
# -------------------------------------------------

write(JAVA / "MainActivity.kt", r'''
package com.gramsetu.customer

import android.Manifest
import android.app.AlertDialog
import android.app.NotificationChannel
import android.app.NotificationManager
import android.os.Build
import android.content.pm.PackageManager
import android.location.LocationListener
import android.location.LocationManager
import android.location.Geocoder
import android.os.Looper
import android.content.Intent
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Typeface
import android.util.LruCache
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.view.MotionEvent
import android.view.animation.Animation
import android.view.animation.TranslateAnimation
import android.view.animation.DecelerateInterpolator
import android.widget.ViewFlipper
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ImageView
import android.widget.ScrollView
import java.net.URL
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import android.widget.TextView
import android.widget.Toast

import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.widget.doAfterTextChanged
import androidx.lifecycle.lifecycleScope

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

import org.json.JSONArray
import org.json.JSONObject

import java.text.DateFormat
import java.util.Date
import java.util.Locale
import java.util.UUID

class MainActivity : ComponentActivity() {

    private lateinit var db: StoreDatabase

    private lateinit var content: LinearLayout

    private lateinit var navigation: LinearLayout

    private lateinit var cartButton: Button

    private lateinit var addressLabel: TextView

    private lateinit var walletShortcut: TextView

    private lateinit var profileShortcut: ImageView

    private var homeFlipper: ViewFlipper? = null

    private lateinit var search: EditText

    private lateinit var scroll: ScrollView

    private var state = JSONObject()

    private var products = listOf<JSONObject>()

    private var productMap = mapOf<String, JSONObject>()

    private var page = "Home"
    private val pageHistory = mutableListOf<String>()

    private var gpsSummary = ""
    private var currentLocationLabel = ""
    private val notificationPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) toast("Notifications enabled.")
    }

    private var trackedOrderId = ""
    private var selectedProductId = ""
    private var selectedOrderId = ""
    private var selectedRequestId = ""
    private var selectedTicketId = ""
    private var selectedCouponCode = ""
    private var selectedNotificationMessage = ""
    private var selectedNotificationTime = 0L

    private var formTitle = ""
    private var formReturnPage = "Profile"
    private var formFields = linkedMapOf<String, String>()
    private var formExisting = JSONObject()
    private var formSubmit: ((JSONObject) -> Unit)? = null

    private var selectTitle = ""
    private var selectOptions = listOf<String>()
    private var selectReturnPage = "Home"
    private var selectCallback: ((String) -> Unit)? = null

    private var category = ""

    private var limit = 16

    private var ready = false

    private var saving = false

    private var activeCoupon = ""

    private var payment = "COD"

    private val imageExecutor = Executors.newFixedThreadPool(3)

    private val imageCache = object : LruCache<String, Bitmap>(
        (Runtime.getRuntime().maxMemory() / 1024L / 8L).toInt()
    ) {
        override fun sizeOf(key: String, value: Bitmap): Int = value.byteCount / 1024
    }

    private var sort = "Popular"

    private var deliveryFilter = "All"
    private var priceFilter = "All prices"
    private var deliverySlot = "As soon as possible"
    private var deliveryInstructions = ""

    private var addressReturn = "Profile"

    private val green = Color.parseColor("#075E3B")

    private val grey = Color.parseColor("#64776D")

    private val dark = Color.parseColor("#172B24")

    private val red = Color.parseColor("#B92B2B")

    private val blue = Color.parseColor("#2563EB")

    private val purple = Color.parseColor("#7C3AED")

    override fun onCreate(savedInstanceState: Bundle?) {

        super.onCreate(savedInstanceState)

        setContentView(R.layout.activity_main)

        content = findViewById(R.id.content)

        navigation = findViewById(R.id.navigation)

        cartButton = findViewById(R.id.cart)

        addressLabel = findViewById(R.id.address)

        walletShortcut = findViewById(R.id.wallet)

        profileShortcut = findViewById(R.id.profileShortcut)

        walletShortcut.setOnClickListener { go("Wallet") }

        profileShortcut.setOnClickListener { go("Profile") }

        search = findViewById(R.id.search)

        scroll = findViewById(R.id.scroll)

        val root = findViewById<View>(R.id.root)

        ViewCompat.setOnApplyWindowInsetsListener(root) {
            view, insets ->

            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars()
            )

            view.setPadding(
                bars.left,
                bars.top,
                bars.right,
                bars.bottom
            )

            insets
        }

        db = StoreDatabase.get(applicationContext)

        cartButton.setOnClickListener {
            go("Cart")
        }

        addressLabel.setOnClickListener {

            addressReturn = page

            go("Addresses")
        }

        search.setOnEditorActionListener { _, actionId, _ ->
            if (actionId == android.view.inputmethod.EditorInfo.IME_ACTION_SEARCH) {
                rememberSearch(search.text.toString().trim())
                search.clearFocus()
                render()
                true
            } else false
        }

        search.doAfterTextChanged {

            if (ready && search.hasFocus()) {

                page = "Search"

                limit = 16

                render()
            }
        }

        onBackPressedDispatcher.addCallback(
            this,
            object : OnBackPressedCallback(true) {

                override fun handleOnBackPressed() {

                    if (pageHistory.isNotEmpty()) {
                        page = pageHistory.removeAt(pageHistory.lastIndex)
                        render()
                    } else if (page == "Home") {
                        finish()
                    } else {
                        page = "Home"
                        render()
                    }
                }
            }
        )

        createNotificationChannel()
        loadStore()
        requestInitialLocationOnce()
    }

    private fun requestInitialLocationOnce() {
        val prefs = getSharedPreferences("gram_setu_location", MODE_PRIVATE)
        currentLocationLabel = prefs.getString("label", "") ?: ""
        if (prefs.getBoolean("asked", false)) {
            requestNotificationPermissionIfNeeded()
            return
        }
        prefs.edit().putBoolean("asked", true).apply()
        val fine = ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        val coarse = ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED
        if (fine || coarse) {
            fetchCurrentLocation()
            requestNotificationPermissionIfNeeded()
        } else {
            locationPermissionLauncher.launch(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION))
        }
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                "gram_setu_updates",
                "GRAM SETU updates",
                NotificationManager.IMPORTANCE_DEFAULT
            ).apply { description = "Order and account updates" }
            getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
        }
    }

    private fun requestNotificationPermissionIfNeeded() {
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) !=
                PackageManager.PERMISSION_GRANTED
        ) {
            notificationPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
    }

    private var thisLocationListener: LocationListener? = null

    private val locationPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { grants ->
        if (grants.values.any { it }) fetchCurrentLocation()
        else toast("Location permission denied. You can add an address manually.")
        requestNotificationPermissionIfNeeded()
    }

    private fun fetchCurrentLocation() {
        val fine = ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
        val coarse = ContextCompat.checkSelfPermission(this, Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED
        if (!fine && !coarse) {
            locationPermissionLauncher.launch(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION))
            return
        }
        try {
            val manager = getSystemService(LOCATION_SERVICE) as LocationManager
            val listener = LocationListener { location ->
                gpsSummary = String.format(Locale.US, "Current location %.5f, %.5f", location.latitude, location.longitude)
                thisLocationListener?.let { manager.removeUpdates(it) }
                resolveLocationLabel(location.latitude, location.longitude)
            }
            thisLocationListener = listener
            val provider = when {
                fine && manager.isProviderEnabled(LocationManager.GPS_PROVIDER) -> LocationManager.GPS_PROVIDER
                manager.isProviderEnabled(LocationManager.NETWORK_PROVIDER) -> LocationManager.NETWORK_PROVIDER
                else -> null
            }
            if (provider == null) { toast("Enable device location and try again."); return }
            val last = manager.getLastKnownLocation(provider)
            if (last != null) {
                gpsSummary = String.format(Locale.US, "Current location %.5f, %.5f", last.latitude, last.longitude)
                resolveLocationLabel(last.latitude, last.longitude)
            }
            manager.requestLocationUpdates(provider, 0L, 0f, listener, Looper.getMainLooper())
            toast("Fetching device location…")
        } catch (e: SecurityException) {
            toast("Location permission is required.")
        } catch (e: Exception) {
            toast("Unable to fetch location. Check device GPS.")
        }
    }

    private fun resolveLocationLabel(latitude: Double, longitude: Double) {
        lifecycleScope.launch {
            val label = withContext(Dispatchers.IO) {
                try {
                    val geocoder = Geocoder(this@MainActivity, Locale.getDefault())
                    @Suppress("DEPRECATION")
                    val result = geocoder.getFromLocation(latitude, longitude, 1)
                    val place = result?.firstOrNull()
                    listOfNotNull(place?.subLocality, place?.locality ?: place?.subAdminArea, place?.adminArea)
                        .filter { it.isNotBlank() }.distinct().joinToString(", ")
                } catch (_: Exception) { "" }
            }
            currentLocationLabel = label.ifBlank { "Current location selected" }
            getSharedPreferences("gram_setu_location", MODE_PRIVATE).edit().putString("label", currentLocationLabel).apply()
            if (ready && page == "Home") render()
            toast("Current location selected.")
        }
    }

    private fun emptyState(): JSONObject {

        return JSONObject().apply {

            put("cart", JSONObject())

            put("wishlist", JSONObject())

            put("saved", JSONObject())

            put("stockUsed", JSONObject())

            put("orders", JSONArray())

            put("addresses", JSONArray())

            put("requests", JSONArray())

            put("tickets", JSONArray())

            put("notifications", JSONArray())

            put("compare", JSONArray())

            put("productReviews", JSONArray())

            put("profile", JSONObject())

            put("walletBalance", 0L)

            put("walletTransactions", JSONArray())

            put("defaultAddress", "")
        }
    }

    private fun loadStore() {

        lifecycleScope.launch {

            try {

                val result = withContext(Dispatchers.IO) {

                    val raw = assets.open("products.json")
                        .bufferedReader()
                        .use { it.readText() }

                    val catalog = JSONArray(raw)

                    val list = List(catalog.length()) {
                        catalog.getJSONObject(it)
                    }

                    require(list.size >= 560)

                    require(
                        list.map {
                            it.getString("id")
                        }.distinct().size == list.size
                    )

                    list
                }

                products = result

                productMap = products.associateBy {
                    it.getString("id")
                }

                state = db.stateDao().load()?.let {

                    JSONObject(it.data)

                } ?: emptyState()

                ready = true

                render()

            } catch (e: Exception) {

                content.removeAllViews()

                heading("Unable to open store")

                text(e.message ?: "Database loading failed.")

                button("Try again") {
                    loadStore()
                }
            }
        }
    }

    private fun update(
        destination: String = page,
        message: String = "",
        change: (JSONObject) -> Unit
    ) {

        if (!ready || saving) return

        saving = true

        val candidate = JSONObject(state.toString())

        try {

            change(candidate)

        } catch (e: Exception) {

            saving = false

            toast(e.message ?: "Invalid information.")

            return
        }

        lifecycleScope.launch {

            try {

                withContext(Dispatchers.IO) {

                    db.stateDao().save(
                        CustomerState(
                            data = candidate.toString()
                        )
                    )
                }

                state = candidate

                if (message.isNotBlank()) {
                    toast(message)
                }

                if (destination != page) {

                    go(destination)

                } else {

                    render()
                }

            } catch (e: Exception) {

                toast("Unable to save changes.")

            } finally {

                saving = false
            }
        }
    }

    override fun onPause() {
        homeFlipper?.stopFlipping()
        super.onPause()
    }

    override fun onResume() {
        super.onResume()
        if (ready && page == "Home") homeFlipper?.startFlipping()
    }

    private fun go(destination: String) {

        if (!ready) return

        if (destination != "Home") {
            homeFlipper?.stopFlipping()
            homeFlipper = null
        }

        if (destination != "Search") {

            search.clearFocus()

            search.text.clear()
        }

        if (destination != page) pageHistory.add(page)
        page = destination

        limit = 16

        scroll.scrollTo(0, 0)

        render()
    }

    private fun render() {

        if (!ready) return

        content.removeAllViews()

        val cart = state.getJSONObject("cart")

        val count = cart.keys()
            .asSequence()
            .sumOf { cart.optInt(it) }

        cartButton.text = "Cart ($count)"

        addressLabel.text = selectedAddress()?.let {
            "Deliver to " + it.optString("area") +
                ", " + it.optString("city") + "  ▾"
        } ?: currentLocationLabel.ifBlank { "Add delivery address  ▾" }

        search.visibility = if (
            page in listOf("Home", "Search", "Category")
        ) View.VISIBLE else View.GONE

        bottomNavigation()

        when (page) {

            "Home" -> home()

            "Categories" -> categories()

            "Category" -> {
                heading(category)
                listing(products.filter { it.getString("category") == category })
            }
            "Search" -> searchResults()
            "ProductDetails" -> productDetails()
            "Compare" -> compareProducts()
            "Wishlist" -> wishlist()
            "SavedItems" -> savedItems()
            "Cart" -> cartScreen(false)
            "Checkout" -> cartScreen(true)
            "Addresses" -> addresses()
            "Profile" -> profile()
            "Wallet" -> wallet()
            "Orders" -> orders()
            "OrderDetails" -> orderDetails()
            "Invoice" -> invoicePage()
            "Tracking" -> tracking()
            "Requests" -> requests()
            "RequestDetails" -> requestDetails()
            "Support" -> support()
            "FAQ" -> faq()
            "TicketDetails" -> ticketDetails()
            "Coupons" -> coupons()
            "CouponDetails" -> couponDetails()
            "Notifications" -> notifications()
            "NotificationDetails" -> notificationDetails()
            "Form" -> formPage()
            "Select" -> selectPage()
            "Privacy" -> privacyPage()
            else -> home()
        }
    }

    private fun bottomNavigation() {
        navigation.removeAllViews()
        navigation.setPadding(dp(5), dp(5), dp(5), dp(5))
        val tabs = listOf(
            Triple("Home", "⌂", "Home"),
            Triple("Categories", "▦", "Categories"),
            Triple("Search", "⌕", "Search"),
            Triple("Wishlist", "♡", "Saved"),
            Triple("Profile", "◉", "Profile")
        )
        tabs.forEach { (destination, symbol, label) ->
            val item = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER
                isClickable = true
                isFocusable = true
                setPadding(dp(2), dp(3), dp(2), dp(3))
                setOnClickListener {
                    go(destination)
                    if (destination == "Search") search.requestFocus()
                }
            }
            val active = page == destination || (destination == "Search" && page == "Category")
            val colour = if (active) green else grey
            TextView(this).apply {
                text = symbol
                textSize = 21f
                gravity = Gravity.CENTER
                setTextColor(colour)
                item.addView(this)
            }
            TextView(this).apply {
                text = label
                textSize = 10f
                gravity = Gravity.CENTER
                setTypeface(null, if (active) Typeface.BOLD else Typeface.NORMAL)
                setTextColor(colour)
                item.addView(this)
            }
            navigation.addView(item, LinearLayout.LayoutParams(0, dp(54), 1f))
        }
    }

    private fun home() {
        val intro = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(2), dp(4), dp(2), dp(2))
        }
        text("Fresh groceries. Better everyday.", intro, 21f, dark, true)
        text("Discover essentials from your neighbourhood", intro, 12f, grey)
        content.addView(intro)

        homeFlipper?.stopFlipping()
        val slides = listOf(
            Triple("Freshness at your doorstep", "Everyday essentials, just a tap away.", "Fruits & Vegetables"),
            Triple("Stock up. Save more.", "Pantry favourites for every home.", "Grocery & Staples"),
            Triple("Goodness for every day", "Milk, dairy and breakfast essentials.", "Milk & Dairy"),
            Triple("Care that comes home", "Personal care and household favourites.", "Personal Care"),
            Triple("Shop local with GRAM SETU", "Explore more products near you.", "Snacks & Beverages")
        )
        val flipper = ViewFlipper(this).apply {
            setFlipInterval(5600)
            inAnimation = TranslateAnimation(Animation.RELATIVE_TO_SELF, 1f, Animation.RELATIVE_TO_SELF, 0f, Animation.RELATIVE_TO_SELF, 0f, Animation.RELATIVE_TO_SELF, 0f).apply {
                duration = 620
                interpolator = DecelerateInterpolator()
            }
            outAnimation = TranslateAnimation(Animation.RELATIVE_TO_SELF, 0f, Animation.RELATIVE_TO_SELF, -1f, Animation.RELATIVE_TO_SELF, 0f, Animation.RELATIVE_TO_SELF, 0f).apply {
                duration = 620
                interpolator = DecelerateInterpolator()
            }
        }
        slides.forEach { slide ->
            val hero = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                background = GradientDrawable(
                    GradientDrawable.Orientation.LEFT_RIGHT,
                    intArrayOf(Color.parseColor("#075E3B"), Color.parseColor("#15975D"))
                ).apply { cornerRadius = dp(22).toFloat() }
                setPadding(dp(16), dp(15), dp(16), dp(15))
            }
            flipper.addView(hero, ViewFlipper.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ))
            val heroRow = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }
            val copy = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
            text("GRAM SETU • DAILY PICKS", copy, 10f, Color.WHITE, true)
            text(slide.first, copy, 18f, Color.WHITE, true).maxLines = 2
            text(slide.second, copy, 11f, Color.WHITE).maxLines = 2
            button("Shop now  →", copy, false) {
                category = slide.third
                deliveryFilter = "All"
                go("Category")
            }
            heroRow.addView(copy, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
            val imageWidth = minOf(116, maxOf(88, resources.configuration.screenWidthDp / 3))
            photo(heroRow, categoryImage(slide.third), 112, dp(imageWidth))
            hero.addView(heroRow)
        }
        var touchStartX = 0f
        flipper.setOnTouchListener { _, event ->
            when (event.actionMasked) {
                MotionEvent.ACTION_DOWN -> touchStartX = event.x
                MotionEvent.ACTION_UP -> {
                    val delta = event.x - touchStartX
                    if (kotlin.math.abs(delta) > dp(52)) {
                        if (delta < 0) flipper.showNext() else flipper.showPrevious()
                    }
                }
            }
            false
        }
        content.addView(flipper, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ))
        homeFlipper = flipper
        flipper.startFlipping()

        val categoryHeader = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        text("Shop by category", categoryHeader, 20f, dark, true)
        val all = TextView(this).apply {
            text = "View all  →"
            textSize = 12f
            setTextColor(green)
            setOnClickListener { go("Categories") }
        }
        categoryHeader.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        categoryHeader.addView(all)
        content.addView(categoryHeader)

        val names = orderedCategoryNames()
        val columns = when {
            resources.configuration.smallestScreenWidthDp >= 600 -> 5
            resources.configuration.screenWidthDp >= 380 -> 4
            else -> 3
        }
        val tileImageSize = ((resources.configuration.screenWidthDp - 44 - (columns - 1) * 8) / columns).coerceIn(68, 112)
        val grid = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        names.chunked(columns).forEach { rowNames ->
            val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            rowNames.forEach { name ->
                val tile = LinearLayout(this).apply {
                    orientation = LinearLayout.VERTICAL
                    gravity = Gravity.CENTER
                    setPadding(dp(4), dp(5), dp(4), dp(7))
                    setOnClickListener { category = name; deliveryFilter = "All"; go("Category") }
                }
                val imageBox = LinearLayout(this).apply {
                    gravity = Gravity.CENTER
                    setBackgroundColor(Color.parseColor("#E4F4F1"))
                    background = GradientDrawable().apply {
                        cornerRadius = dp(15).toFloat()
                        setColor(Color.parseColor("#E4F4F1"))
                    }
                }
                photo(imageBox, categoryImage(name), tileImageSize, -1)
                tile.addView(imageBox, LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.MATCH_PARENT, dp(tileImageSize)
                ))
                val label = text(name, tile, 11f, dark, true)
                label.gravity = Gravity.CENTER
                label.maxLines = 2
                label.minLines = 2
                row.addView(tile, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
            }
            repeat(columns - rowNames.size) {
                row.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
            }
            grid.addView(row)
        }
        content.addView(grid)

        heading("Delivery choices")
        val deliveryRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        listOf(
            Triple("Express", "30–60 min target", "EXPRESS"),
            Triple("Next day", "Scheduled delivery", "NEXT_DAY"),
            Triple("Special", "On request", "SPECIAL")
        ).forEach { item ->
            val card = panel(parent = deliveryRow, compact = true)
            text("◷  " + item.first, card, 13f, green, true)
            text(item.second, card, 10f, grey)
            card.setOnClickListener { deliveryFilter = item.third; go("Search") }
        }
        content.addView(deliveryRow)

        heading("Popular near you")
        text("Customer favourites", content, 12f, grey)
        productGrid(products.filter { it.optBoolean("bestSeller") }.take(8))

        val offer = panel(true)
        text("Daily deals", offer, 19f, Color.WHITE, true)
        text("Discover current savings on everyday essentials.", offer, 12f, Color.WHITE)
        button("Explore offers  →", offer, false) { go("Coupons") }

        heading("Fresh picks for today")
        productGrid(products.filter { it.getString("delivery") == "EXPRESS" }.take(6))

        val cartCount = state.getJSONObject("cart").keys().asSequence().sumOf { state.getJSONObject("cart").optInt(it) }
        val cartEntry = panel()
        cartEntry.orientation = LinearLayout.HORIZONTAL
        cartEntry.gravity = Gravity.CENTER_VERTICAL
        text("Your cart  •  $cartCount items", cartEntry, 15f, dark, true)
        button("View cart  →", cartEntry, false) { go("Cart") }

        heading("Recently viewed")
        val recent = recentlyViewedProducts()
        if (recent.isEmpty()) text("Products you view will appear here.", content, 12f, grey)
        else productGrid(recent.take(4))

        val request = panel()
        text("Looking for something specific?", request, 17f, dark, true)
        text("Request a product that is not listed.", request, 12f, grey)
        button("Request a product", request) { go("Requests") }
    }

    private fun promoCard(title: String, subtitle: String, categoryName: String, action: String) {
        val card = panel()
        card.setPadding(dp(13), dp(12), dp(13), dp(12))
        card.background = GradientDrawable().apply { cornerRadius = dp(18).toFloat(); setColor(Color.parseColor("#F0F8F0")); setStroke(dp(1), Color.parseColor("#E2EFE3")) }
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val copy = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        text(title, copy, 17f, green, true)
        text(subtitle, copy, 12f, dark)
        button(action, copy) { category = categoryName; deliveryFilter = "All"; go("Category") }
        row.addView(copy, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        photo(row, categoryImage(categoryName), 116, dp(126))
        card.addView(row)
    }
    private fun categories() {

        heading("Shop by category")
        text("Browse everyday essentials and more", content, 13f, grey)

        categoryGrid(orderedCategoryNames())
    }

    private fun orderedCategoryNames(): List<String> {
        val priority = listOf(
            "Fruits & Vegetables", "Milk & Dairy", "Grocery & Staples",
            "Snacks & Beverages", "Bakery & Breakfast", "Personal Care",
            "Beauty & Cosmetics", "Household Cleaning", "Kitchen & Dining",
            "Electronics", "Mobile & Accessories", "Home Appliances",
            "Fashion & Clothing", "Footwear & Accessories", "Hardware & Tools",
            "Agriculture Products", "Furniture & Home Decor", "Stationery & Books",
            "Toys & Baby Products", "Pet Supplies"
        )
        val available = products.map { it.getString("category") }.distinct()
        return priority.filter { it in available } + available.filter { it !in priority }.sorted()
    }

    private fun searchResults() {

        val q = search.text.toString().trim()
        val recent = recentSearches()
        if (q.isBlank() && recent.isNotEmpty()) {
            heading("Recent searches")
            val recentRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            recent.take(5).forEach { term ->
                button(term, recentRow, false) { search.setText(term); search.setSelection(search.text.length) }
            }
            content.addView(recentRow)
        }

        heading(
            if (q.isEmpty()) "All Products"
            else "Search results"
        )

        val list = products.filter { product ->

            listOf(
                "name", "brand",
                "category",
                "subcategory", "description",
                "keywords"
            ).any { field ->

                product.optString(field)
                    .contains(q, ignoreCase = true)
            }
        }

        if (list.isEmpty()) {

            text("No matching products.")

            button("Request this product") {
                requestForm(q)
            }

        } else {

            listing(list)
        }
    }

    private fun listing(source: List<JSONObject>) {

        button("Sort: $sort") {

            select(
                "Sort products",
                listOf(
                    "Popular",
                    "Price low to high",
                    "Price high to low",
                    "Highest rated",
                    "Biggest discount"
                )
            ) {

                sort = it

                render()
            }
        }

        button("Compare selected (${compareIds().size}/4)") { go("Compare") }

        button("Price: $priceFilter") {
            select("Filter by price", listOf("All prices", "Under ₹100", "₹100–₹500", "₹500–₹2,000", "₹2,000–₹10,000", "₹10,000+")) { priceFilter = it; render() }
        }

        button("Delivery: $deliveryFilter") {

            select(
                "Select delivery",
                listOf(
                    "All",
                    "EXPRESS",
                    "NEXT_DAY",
                    "SPECIAL",
                    "In stock"
                )
            ) {

                deliveryFilter = it

                render()
            }
        }

        var result = source.filter { product ->

            val inDelivery = when (deliveryFilter) {

                "All" -> true

                "In stock" -> stock(product) > 0

                else -> product.getString("delivery") ==
                    deliveryFilter
            }
            val price = product.getLong("price")
            val inPrice = when (priceFilter) {
                "Under ₹100" -> price < 10000L
                "₹100–₹500" -> price in 10000L..49999L
                "₹500–₹2,000" -> price in 50000L..199999L
                "₹2,000–₹10,000" -> price in 200000L..999999L
                "₹10,000+" -> price >= 1000000L
                else -> true
            }
            inDelivery && inPrice
        }

        result = when (sort) {

            "Price low to high" ->
                result.sortedBy { it.getLong("price") }

            "Price high to low" ->
                result.sortedByDescending {
                    it.getLong("price")
                }

            "Highest rated" ->
                result.sortedByDescending {
                    it.getDouble("rating")
                }

            "Biggest discount" ->
                result.sortedByDescending {
                    discount(it)
                }

            else ->
                result.sortedByDescending {
                    it.getInt("reviews")
                }
        }

        text("${result.size} products found")

        productGrid(result.take(limit))

        if (result.size > limit) {

            button("Load more products") {

                val oldPosition = scroll.scrollY

                limit += 16

                render()

                scroll.post {
                    scroll.scrollTo(0, oldPosition)
                }
            }
        }
    }

    private fun stock(
        p: JSONObject,
        source: JSONObject = state
    ): Int {

        return p.getInt("stock") -
            source.getJSONObject("stockUsed")
                .optInt(p.getString("id"), 0)
    }

    private fun discount(p: JSONObject): Long {

        val mrp = p.getLong("mrp")

        return 100L *
            (mrp - p.getLong("price")) / mrp
    }

    private fun gridColumns(): Int {
        val widthDp = resources.displayMetrics.widthPixels / resources.displayMetrics.density
        return when {
            widthDp >= 900f -> 4
            widthDp >= 600f -> 3
            else -> 2
        }
    }

    private fun productGrid(items: List<JSONObject>) {
        items.chunked(gridColumns()).forEach { pair ->
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.TOP
            }
            content.addView(row, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ))
            pair.forEach { productCard(it, row) }
            if (pair.size == 1) row.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        }
    }

    private fun categoryGrid(names: List<String>) {
        names.chunked(gridColumns()).forEach { pair ->
            val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            content.addView(row, LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ))
            pair.forEach { name ->
                val tile = panel(parent = row, compact = true)
                photo(tile, categoryImage(name), 112, LinearLayout.LayoutParams.MATCH_PARENT)
                text(name, tile, 14f, dark, true)
                val count = products.count { it.optString("category") == name }
                text(count.toString() + " products", tile, 12f, grey)
                button("Explore", tile) {
                    category = name
                    deliveryFilter = "All"
                    go("Category")
                }
            }
            if (pair.size == 1) row.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        }
    }

    private fun productCard(product: JSONObject, parent: LinearLayout = content) {
        val box = panel(parent = parent, compact = parent !== content)
        val id = product.getString("id")
        val hero = photo(box, product.optString("imageAsset"), 132, LinearLayout.LayoutParams.MATCH_PARENT)
        hero.setOnClickListener {
            selectedProductId = id
            go("ProductDetails")
        }
        text(product.getString("name"), box, 14f, dark, true).setOnClickListener {
            selectedProductId = id
            go("ProductDetails")
        }
        text(product.getString("unit") + "  •  ★ " + product.getDouble("rating"), box, 11f, grey)
        text(Pricing.money(product.getLong("price")), box, 16f, dark, true)
        text(discount(product).toString() + "% OFF  •  " + product.getString("eta"), box, 11f, green, true)
        button("ADD +", box) {
            if (stock(product) > 0) addToCartWithPopup(id) else toast("Out of stock")
        }
        button("View details", box, false) {
            selectedProductId = id
            go("ProductDetails")
        }
    }

    private fun details(p: JSONObject) {
        selectedProductId = p.getString("id")
        go("ProductDetails")
    }

    private fun compareIds(): MutableList<String> {
        val raw = getSharedPreferences("gram_setu_commerce", MODE_PRIVATE).getString("compare_ids", "[]") ?: "[]"
        return try {
            val array = JSONArray(raw)
            List(array.length()) { array.getString(it) }.filter { productMap.containsKey(it) }.toMutableList()
        } catch (_: Exception) { mutableListOf() }
    }

    private fun saveCompareIds(ids: List<String>) {
        val array = JSONArray()
        ids.distinct().take(4).forEach { array.put(it) }
        getSharedPreferences("gram_setu_commerce", MODE_PRIVATE).edit().putString("compare_ids", array.toString()).apply()
    }

    private fun toggleCompare(id: String) {
        val ids = compareIds()
        if (id in ids) ids.remove(id) else {
            if (ids.size >= 4) { toast("Compare up to four products at a time."); return }
            ids.add(id)
        }
        saveCompareIds(ids)
        render()
    }

    private fun compareProducts() {
        heading("Compare products")
        val ids = compareIds()
        if (ids.isEmpty()) {
            text("Add products to comparison from their product pages.")
            button("Browse products") { go("Search") }
            return
        }
        text("Compare up to four products side by side.", content, 13f, grey)
        val items = ids.mapNotNull { productMap[it] }
        val rows = listOf(
            "Product" to { p: JSONObject -> p.optString("name") },
            "Brand" to { p: JSONObject -> p.optString("brand") },
            "Category" to { p: JSONObject -> p.optString("category") },
            "Price" to { p: JSONObject -> Pricing.money(p.optLong("price")) },
            "MRP" to { p: JSONObject -> Pricing.money(p.optLong("mrp")) },
            "Discount" to { p: JSONObject -> discount(p).toString() + "% OFF" },
            "Pack / Unit" to { p: JSONObject -> p.optString("unit") },
            "Rating" to { p: JSONObject -> "★ " + p.optDouble("rating") },
            "Availability" to { p: JSONObject -> stock(p).toString() + " in stock" },
            "Delivery" to { p: JSONObject -> p.optString("eta") },
            "Description" to { p: JSONObject -> p.optString("description") }
        )
        rows.forEach { (label, value) ->
            val card = panel()
            text(label, card, 13f, green, true)
            val line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
            items.forEach { p ->
                val cell = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(5), dp(4), dp(5), dp(4)) }
                if (label == "Product") photo(cell, p.optString("imageAsset"), 100, LinearLayout.LayoutParams.MATCH_PARENT)
                text(value(p), cell, 12f, dark, label == "Product" || label == "Price")
                line.addView(cell, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
            }
            card.addView(line)
        }
        items.forEach { p ->
            val card = panel()
            text(p.optString("name"), card, 15f, dark, true)
            button("Remove from comparison", card, false) { toggleCompare(p.optString("id")) }
            button("View product", card) { selectedProductId = p.optString("id"); go("ProductDetails") }
        }
        button("Clear comparison", content, false) { saveCompareIds(emptyList()); render() }
        button("Continue shopping") { go("Search") }
    }

    private fun recordRecentlyViewed(id: String) {
        val prefs = getSharedPreferences("gram_setu_commerce", MODE_PRIVATE)
        val ids = try {
            val array = JSONArray(prefs.getString("recent_ids", "[]") ?: "[]")
            List(array.length()) { array.getString(it) }.toMutableList()
        } catch (_: Exception) { mutableListOf() }
        ids.remove(id)
        ids.add(0, id)
        val saved = JSONArray()
        ids.take(12).forEach { saved.put(it) }
        prefs.edit().putString("recent_ids", saved.toString()).apply()
    }

    private fun recentlyViewedProducts(): List<JSONObject> {
        val prefs = getSharedPreferences("gram_setu_commerce", MODE_PRIVATE)
        return try {
            val array = JSONArray(prefs.getString("recent_ids", "[]") ?: "[]")
            List(array.length()) { productMap[array.getString(it)] }.filterNotNull()
        } catch (_: Exception) { emptyList() }
    }

    private fun rememberSearch(query: String) {
        val prefs = getSharedPreferences("gram_setu_commerce", MODE_PRIVATE)
        val terms = try {
            val array = JSONArray(prefs.getString("recent_searches", "[]") ?: "[]")
            List(array.length()) { array.getString(it) }.toMutableList()
        } catch (_: Exception) { mutableListOf() }
        terms.removeAll { it.equals(query, true) }
        terms.add(0, query)
        val saved = JSONArray()
        terms.take(8).forEach { saved.put(it) }
        prefs.edit().putString("recent_searches", saved.toString()).apply()
    }

    private fun recentSearches(): List<String> {
        val prefs = getSharedPreferences("gram_setu_commerce", MODE_PRIVATE)
        return try {
            val array = JSONArray(prefs.getString("recent_searches", "[]") ?: "[]")
            List(array.length()) { array.getString(it) }
        } catch (_: Exception) { emptyList() }
    }

    private fun productDetails() {
        val p = productMap[selectedProductId]
        if (p == null) {
            heading("Product unavailable")
            button("Back to products") { go("Search") }
            return
        }
        val hero = panel()
        photo(hero, p.optString("imageAsset"), 280, LinearLayout.LayoutParams.MATCH_PARENT)
        text(p.getString("name"), hero, 23f, dark, true)
        text(Pricing.money(p.getLong("price")) + "  •  " + p.getString("unit"), hero, 20f, green, true)
        text("MRP " + Pricing.money(p.getLong("mrp")) + "  •  " + discount(p) + "% OFF", hero, 13f, grey)
        text("★ " + p.getDouble("rating") + "  (" + p.getInt("reviews") + " reviews)", hero, 13f, grey)
        text(p.getString("description"), hero, 15f, dark)
        text("Brand: " + p.getString("brand"), hero)
        p.optJSONObject("imageAttribution")?.let { credit ->
            text("Photo credit: " + credit.optString("creator", "Open-license contributor"), hero, 10f, grey)
            text(credit.optString("imageTitle") + " • " + credit.optString("license"), hero, 9f, grey)
            text(credit.optString("sourceUrl"), hero, 9f, grey)
        }
        text("Category: " + p.getString("category") + " / " + p.getString("subcategory"), hero)
        text("Pack size: " + p.getString("unit"), hero)
        text("Delivery: " + p.getString("eta"), hero, 14f, green, true)
        text("Availability: " + stock(p) + " units", hero)
        recordRecentlyViewed(p.getString("id"))
        button(if (p.getString("id") in compareIds()) "Remove from comparison" else "Add to comparison", hero, false) {
            toggleCompare(p.getString("id"))
        }
        button("Add to cart", hero) {
            if (stock(p) > 0) addToCartWithPopup(p.getString("id")) else toast("Out of stock")
        }
        button("Add to wishlist", hero, false) {
            update {
                it.getJSONObject("wishlist").put(p.getString("id"), true)
            }
        }
        button("Share product", hero, false) {
            val share = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_TEXT, p.optString("name") + " • " + Pricing.money(p.optLong("price")) + " on GRAM SETU")
            }
            startActivity(Intent.createChooser(share, "Share product"))
        }
        heading("Your reviews on this device")
        val reviews = state.optJSONArray("productReviews") ?: JSONArray()
        val ownReviews = List(reviews.length()) { reviews.optJSONObject(it) }
            .filterNotNull().filter { it.optString("productId") == p.optString("id") }.reversed()
        if (ownReviews.isEmpty()) text("You have not reviewed this product yet.", content, 13f, grey)
        ownReviews.forEach { review ->
            val reviewCard = panel()
            text("★ " + review.optInt("rating") + "/5", reviewCard, 15f, green, true)
            text(review.optString("review"), reviewCard, 14f, dark)
            text(date(review.optLong("created")), reviewCard, 11f, grey)
        }
        button("Write a review", hero, false) {
            form("Review this product", linkedMapOf("rating" to "Rating (1 to 5)", "review" to "Your feedback"), JSONObject().put("rating", "5")) { result ->
                val rating = result.optString("rating").toIntOrNull() ?: 0
                require(rating in 1..5) { "Rating must be from 1 to 5." }
                require(result.optString("review").isNotBlank()) { "Enter your feedback." }
                update(message = "Your review was saved on this device.") { data ->
                    val savedReviews = data.optJSONArray("productReviews") ?: JSONArray().also { data.put("productReviews", it) }
                    savedReviews.put(JSONObject().put("productId", p.optString("id")).put("rating", rating).put("review", result.optString("review")).put("created", System.currentTimeMillis()))
                }
            }
        }
        button("Back to shopping", hero, false) { go("Search") }
    }

    /**
     * Adds one unit and then shows a compact, branded confirmation dialog.
     * The dialog offers a clear next action: continue shopping or open cart.
     */
    private fun addToCartWithPopup(id: String) {
        if (!ready || saving) return
        val product = productMap[id] ?: return
        val candidate = JSONObject(state.toString())
        try {
            val cart = candidate.getJSONObject("cart")
            val nextQuantity = cart.optInt(id, 0) + 1
            require(nextQuantity <= stock(product, candidate)) {
                "Only ${stock(product, candidate)} available."
            }
            cart.put(id, nextQuantity)
        } catch (e: Exception) {
            toast(e.message ?: "Unable to add this product.")
            return
        }

        saving = true
        lifecycleScope.launch {
            try {
                withContext(Dispatchers.IO) {
                    db.stateDao().save(CustomerState(data = candidate.toString()))
                }
                state = candidate
                render()
                showAddedToCartPopup(id)
            } catch (e: Exception) {
                toast("Unable to save this item to your cart.")
            } finally {
                saving = false
            }
        }
    }

    private fun showAddedToCartPopup(productId: String) {
        val product = productMap[productId] ?: return
        val cart = state.optJSONObject("cart") ?: JSONObject()
        val itemCount = cart.keys().asSequence().sumOf { cart.optInt(it) }
        val total = cart.keys().asSequence().sumOf { key ->
            (productMap[key]?.optLong("price") ?: 0L) * cart.optInt(key)
        }

        val sheet = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(18), dp(20), dp(12))
            background = GradientDrawable().apply {
                cornerRadius = dp(22).toFloat()
                setColor(Color.WHITE)
                setStroke(dp(1), Color.parseColor("#E2EEE6"))
            }
        }
        val success = TextView(this).apply {
            text = "✓  Added to your cart"
            textSize = 18f
            setTextColor(green)
            setTypeface(null, Typeface.BOLD)
            gravity = Gravity.CENTER_VERTICAL
        }
        sheet.addView(success)
        val itemRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(0, dp(14), 0, dp(12))
        }
        photo(itemRow, product.optString("imageAsset"), 68, dp(68))
        val details = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(12), 0, 0, 0)
        }
        text(product.optString("name"), details, 15f, dark, true)
        text(product.optString("unit") + "  •  " + Pricing.money(product.optLong("price")), details, 12f, grey)
        text("Quantity in cart: ${cart.optInt(productId)}", details, 12f, green, true)
        itemRow.addView(details, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
        sheet.addView(itemRow)

        val summary = TextView(this).apply {
            text = "$itemCount item(s)  •  Cart total ${Pricing.money(total)}"
            textSize = 13f
            setTextColor(dark)
            setTypeface(null, Typeface.BOLD)
            setPadding(0, dp(4), 0, dp(12))
        }
        sheet.addView(summary)

        val actions = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }
        val continueButton = Button(this).apply {
            text = "Continue shopping"
            isAllCaps = false
            setTextColor(green)
            setOnClickListener { (tag as? AlertDialog)?.dismiss() }
        }
        val cartButton = Button(this).apply {
            text = "View cart  →"
            isAllCaps = false
            setTextColor(Color.WHITE)
            backgroundTintList = ColorStateList.valueOf(green)
            setOnClickListener {
                (tag as? AlertDialog)?.dismiss()
                go("Cart")
            }
        }
        actions.addView(continueButton, LinearLayout.LayoutParams(0, dp(48), 1f))
        actions.addView(cartButton, LinearLayout.LayoutParams(0, dp(48), 1f))
        sheet.addView(actions)

        val dialog = AlertDialog.Builder(this).setView(sheet).create()
        continueButton.tag = dialog
        cartButton.tag = dialog
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)
        dialog.show()
        dialog.window?.setBackgroundDrawableResource(android.R.color.transparent)
    }

    private fun changeQuantity(
        id: String,
        amount: Int
    ) {

        update {

            val p = requireNotNull(productMap[id])

            val cart = it.getJSONObject("cart")

            val newQuantity =
                cart.optInt(id, 0) + amount

            require(newQuantity <= stock(p, it)) {
                "Only ${stock(p, it)} available."
            }

            if (newQuantity <= 0) {

                cart.remove(id)

            } else {

                cart.put(id, newQuantity)
            }
        }
    }

    private fun wishlist() {

        heading("My Wishlist")

        val wished = state.getJSONObject("wishlist")

        if (wished.length() == 0) {

            text("Save products to find them here.")

            button("Explore products") {
                go("Search")
            }

            return
        }

        products.filter {
            wished.has(it.getString("id"))
        }.forEach {
            productCard(it)
        }
    }

    private fun cartLines(
        source: JSONObject = state
    ): List<Pair<JSONObject, Int>> {

        val cart = source.getJSONObject("cart")

        return cart.keys().asSequence().map { id ->

            requireNotNull(productMap[id]) to cart.getInt(id)

        }.toList()
    }

    private fun calculateBill(
        source: JSONObject = state,
        code: String = activeCoupon
    ): Bill {

        val lines = cartLines(source)

        val subtotal = lines.sumOf { (product, quantity) ->

            require(quantity in 1..stock(product, source)) {
                "Insufficient stock for ${product.getString("name")}."
            }

            product.getLong("price") * quantity
        }

        val orders = list(
            source.getJSONArray("orders")
        ).filter {

            it.optString("status") != "CANCELLED"
        }

        return Pricing.calculate(
            subtotal,
            code,
            orders.size,
            orders.count {
                it.optString("coupon") == code
            }
        )
    }

    private fun cartScreen(checkout: Boolean) {

        heading(if (checkout) "Checkout" else "Your Cart")

        val lines = cartLines()

        if (lines.isEmpty()) {

            text("Your cart is empty.")

            button("Continue shopping") {
                go("Home")
            }

            button("View saved for later") { go("SavedItems") }

            return
        }

        val groups = lines.groupBy {
            it.first.getString("delivery")
        }

        groups.forEach { (type, items) ->

            heading(type.replace("_", " "))

            items.forEach { (product, quantity) ->

                val id = product.getString("id")

                val box = panel()
                photo(box, product.optString("imageAsset"), 132, LinearLayout.LayoutParams.MATCH_PARENT)

                text(
                    product.getString("name"),
                    box,
                    17f,
                    dark,
                    true
                )

                text(
                    product.getString("eta"),
                    box,
                    13f,
                    green
                )

                text(
                    "$quantity × " +
                        Pricing.money(product.getLong("price")) +
                        " = " +
                        Pricing.money(
                            product.getLong("price") * quantity
                        ),
                    box
                )

                if (!checkout) {

                    button("+ Increase quantity", box) {
                        changeQuantity(id, 1)
                    }

                    button("− Decrease quantity", box, false) {
                        changeQuantity(id, -1)
                    }

                    button("Save for later", box, false) {

                        update {

                            it.getJSONObject("saved")
                                .put(id, quantity)

                            it.getJSONObject("cart")
                                .remove(id)
                        }
                    }

                    button("Remove item", box, false) {

                        update {

                            it.getJSONObject("cart")
                                .remove(id)
                        }
                    }
                }
            }
        }

        button(
            if (activeCoupon.isBlank())
                "Apply coupon"
            else
                "Coupon: $activeCoupon"
        ) {
            couponDialog()
        }

        if (activeCoupon.isNotBlank()) {

            button("Remove coupon", content, false) {

                activeCoupon = ""

                render()
            }
        }

        val bill = try {

            calculateBill()

        } catch (e: Exception) {

            text(
                e.message ?: "Check cart details.",
                content,
                15f,
                red
            )

            return
        }

        val summary = panel()

        text("Order Summary", summary, 19f, dark, true)

        text(
            "Subtotal: ${Pricing.money(bill.subtotal)}",
            summary
        )

        text(
            "Coupon discount: −${Pricing.money(bill.discount)}",
            summary,
            14f,
            green
        )

        text(
            "Delivery fee: ${Pricing.money(bill.delivery)}",
            summary
        )

        text(
            "Platform fee: ${Pricing.money(bill.platform)}",
            summary
        )

        text(
            "Total: ${Pricing.money(bill.total)}",
            summary,
            21f,
            green,
            true
        )

        if (!checkout) {

            button("Proceed to checkout") {
                go("Checkout")
            }

            button("View saved for later") { go("SavedItems") }

            return
        }

        heading("Delivery address")

        val address = selectedAddress()

        if (address != null) {

            text(formatAddress(address))

        } else {

            text("Choose an address before ordering.")
        }

        button("Select or add address") {

            addressReturn = "Checkout"

            go("Addresses")
        }

        heading("Delivery preference")
        button("Preferred delivery window: $deliverySlot", content, false) {
            select("Choose delivery preference", listOf("As soon as possible", "Morning (8 AM - 12 PM)", "Afternoon (12 PM - 4 PM)", "Evening (4 PM - 8 PM)")) { deliverySlot = it; render() }
        }
        button(if (deliveryInstructions.isBlank()) "Add delivery instructions" else "Edit delivery instructions", content, false) {
            form("Delivery instructions", linkedMapOf("instructions" to "Gate, landmark or delivery note"), JSONObject().put("instructions", deliveryInstructions)) { result -> deliveryInstructions = result.optString("instructions"); render() }
        }
        heading("Payment method")

        button("✓ Cash on Delivery") {
            payment = "COD"
            render()
        }

        text(
            "Pay in cash when your order is delivered.",
            content,
            13f,
            grey
        )

        if (address != null) {

            button(
                "Place order • ${Pricing.money(bill.total)}"
            ) {
                placeOrder()
            }
        }
    }

    private fun savedItems() {

        val saved = state.getJSONObject("saved")

        if (saved.length() == 0) return

        heading("Saved for later")

        saved.keys().asSequence().toList().forEach { id ->

            val p = productMap[id] ?: return@forEach

            val box = panel()
            photo(box, p.optString("imageAsset"), 132, LinearLayout.LayoutParams.MATCH_PARENT)

            text(p.getString("name"), box, 16f, dark, true)

            button("Move to cart", box) {

                update {

                    val cart = it.getJSONObject("cart")

                    val savedList = it.getJSONObject("saved")

                    val quantity = cart.optInt(id) +
                        savedList.getInt(id)

                    require(quantity <= stock(p, it)) {
                        "Insufficient stock."
                    }

                    cart.put(id, quantity)

                    savedList.remove(id)
                }
            }

            button("Remove", box, false) {

                update {
                    it.getJSONObject("saved").remove(id)
                }
            }
        }
    }

    private fun couponDialog() {
        form(
            "Apply a coupon",
            linkedMapOf("code" to "Enter coupon code"),
            JSONObject().put("code", activeCoupon)
        ) { result ->
            val code = result.optString("code").trim().uppercase(Locale.ROOT)
            calculateBill(state, code)
            activeCoupon = code
            go("Cart")
            toast("Coupon applied")
        }
    }

    private fun selectedAddress(
        source: JSONObject = state
    ): JSONObject? {

        val id = source.optString("defaultAddress")

        return list(
            source.getJSONArray("addresses")
        ).find {

            it.optString("id") == id
        }
    }

    private fun formatAddress(a: JSONObject): String {

        return listOf(
            "name", "mobile", "house",
            "street", "area", "city",
            "state", "pincode", "landmark"
        ).map {

            a.optString(it)

        }.filter {

            it.isNotBlank()

        }.joinToString(", ")
    }

    private fun addresses() {

        heading("My Addresses")

        button("+ Add address") {
            addressForm(null)
        }

        val defaultId = state.optString("defaultAddress")

        list(state.getJSONArray("addresses")).forEach { a ->

            val box = panel()

            val id = a.getString("id")

            text(
                a.optString("type") +
                    if (id == defaultId) " • Default" else "",
                box,
                17f,
                green,
                true
            )

            text(formatAddress(a), box)

            button("Deliver here", box) {

                val destination = if (
                    addressReturn == "Checkout"
                ) "Checkout" else "Home"

                update(destination) {

                    it.put("defaultAddress", id)
                }
            }

            button("Edit address", box, false) {
                addressForm(a)
            }

            button("Delete address", box, false) {

                confirm("Delete this address?") {

                    update {

                        val remaining = list(
                            it.getJSONArray("addresses")
                        ).filter { old ->

                            old.getString("id") != id
                        }

                        it.put(
                            "addresses",
                            jsonArray(remaining)
                        )

                        if (
                            it.optString("defaultAddress") == id
                        ) {

                            it.put(
                                "defaultAddress",
                                remaining.firstOrNull()
                                    ?.optString("id") ?: ""
                            )
                        }
                    }
                }
            }
        }
    }

    private fun addressForm(existing: JSONObject?) {

        val fields = linkedMapOf(

            "name" to "Customer name",

            "mobile" to "Mobile number",

            "house" to "House number",

            "street" to "Street",

            "area" to "Area or village",

            "city" to "City",

            "state" to "State",

            "pincode" to "Pincode",

            "landmark" to "Landmark (optional)",

            "type" to "Home / Work / Other"
        )

        form(
            "Delivery address",
            fields,
            existing ?: JSONObject().put("type", "Home")
        ) { result ->

            val required = fields.keys.filter {
                it != "landmark"
            }

            require(
                required.all {
                    result.optString(it).isNotBlank()
                }
            ) {
                "Complete all required fields."
            }

            require(
                result.getString("mobile")
                    .matches(Regex("[6-9][0-9]{9}"))
            ) {
                "Enter a valid Indian mobile number."
            }

            require(
                result.getString("pincode")
                    .matches(Regex("[1-9][0-9]{5}"))
            ) {
                "Enter a six-digit pincode."
            }

            require(
                result.optString("type").lowercase() in
                    listOf("home", "work", "other")
            ) {
                "Address type must be Home, Work or Other."
            }

            val id = existing?.optString("id")
                ?: UUID.randomUUID().toString()

            result.put("id", id)

            update(message = "Address saved") {

                val addresses = list(
                    it.getJSONArray("addresses")
                ).filter { old ->

                    old.optString("id") != id

                }.toMutableList()

                addresses.add(result)

                it.put("addresses", jsonArray(addresses))

                it.put("defaultAddress", id)
            }
        }
    }

    private fun placeOrder() {

        val orderId = "GS-" +
            UUID.randomUUID().toString()
                .uppercase(Locale.ROOT)

        val coupon = activeCoupon

        val method = payment

        update("Orders", "Order placed successfully: $orderId") { data ->

            val address = requireNotNull(
                selectedAddress(data)
            ) {
                "Select an address."
            }

            val bill = calculateBill(data, coupon)

            val items = JSONArray()

            val stockUsed = data.getJSONObject("stockUsed")

            cartLines(data).forEach { (p, quantity) ->

                val id = p.getString("id")

                require(quantity <= stock(p, data)) {
                    "Insufficient stock."
                }

                stockUsed.put(
                    id,
                    stockUsed.optInt(id) + quantity
                )

                items.put(JSONObject().apply {

                    put("id", id)

                    put("name", p.getString("name"))

                    put("quantity", quantity)

                    put("price", p.getLong("price"))

                    put("delivery", p.getString("delivery"))

                    put("eta", p.getString("eta"))
                })
            }

            val order = JSONObject().apply {

                put("id", orderId)

                put("created", System.currentTimeMillis())

                put("address", formatAddress(address))

                put("status", "PLACED")

                put("items", items)

                put("subtotal", bill.subtotal)

                put("discount", bill.discount)

                put("deliveryFee", bill.delivery)

                put("platformFee", bill.platform)

                put("total", bill.total)

                put("coupon", coupon)

                put("payment", method)
                put("deliverySlot", deliverySlot)
                put("deliveryInstructions", deliveryInstructions)
            }

            data.getJSONArray("orders").put(order)

            data.put("cart", JSONObject())

            notifyLocal(
                data,
                "Your order has been placed: $orderId"
            )
        }

        activeCoupon = ""
    }

    private fun orders() {

        heading("My Orders")

        val orders = list(
            state.getJSONArray("orders")
        ).reversed()

        if (orders.isEmpty()) {

            text("No orders placed yet.")

            return
        }

        orders.forEach { order ->

            val box = panel()

            val id = order.getString("id")

            text(id, box, 14f, green, true)

            text(
                date(order.getLong("created")),
                box
            )

            text(
                "Order status: ${order.getString("status")}",
                box,
                16f,
                dark,
                true
            )

            list(
                order.getJSONArray("items")
            ).forEach { item ->

                productMap[item.optString("id")]?.let { product ->
                    photo(box, product.optString("imageAsset"), 92, LinearLayout.LayoutParams.MATCH_PARENT)
                }

                text(
                    "${item.getString("name")} × " +
                        item.getInt("quantity") +
                        "\n" + item.getString("eta"),
                    box
                )
            }

            text(
                "Total: ${Pricing.money(order.getLong("total"))}",
                box,
                19f,
                green,
                true
            )

            button("Track order", box) {
                trackedOrderId = id
                go("Tracking")
            }

            button("View order details", box) {
                selectedOrderId = id
                go("OrderDetails")
            }

            button("View invoice", box, false) {
                selectedOrderId = id
                go("Invoice")
            }

            button("Share invoice", box, false) {

                val intent = Intent(Intent.ACTION_SEND).apply {

                    type = "text/plain"

                    putExtra(
                        Intent.EXTRA_TEXT,
                        invoice(order)
                    )
                }

                startActivity(
                    Intent.createChooser(
                        intent,
                        "Share GRAM SETU order details"
                    )
                )
            }

            button("Reorder", box, false) {

                update("Cart") { data ->

                    val cart = data.getJSONObject("cart")

                    list(
                        order.getJSONArray("items")
                    ).forEach { item ->

                        val productId = item.getString("id")

                        val p = requireNotNull(
                            productMap[productId]
                        )

                        val quantity = cart.optInt(productId) +
                            item.getInt("quantity")

                        require(quantity <= stock(p, data)) {
                            "Insufficient stock for ${p.getString("name")}."
                        }

                        cart.put(productId, quantity)
                    }
                }
            }

            val elapsed = System.currentTimeMillis() -
                order.getLong("created")

            if (
                order.optString("status") == "PLACED" &&
                elapsed in 0L..900000L
            ) {

                button("Cancel order", box, false) {

                    confirm("Cancel this order?") {

                        cancelOrder(id)
                    }
                }
            }

            button("Get order help", box, false) {
                ticketForm(id)
            }
        }
    }

    private fun selectedOrder(): JSONObject? {
        return list(state.getJSONArray("orders"))
            .firstOrNull { it.optString("id") == selectedOrderId }
    }

    private fun orderDetails() {
        val order = selectedOrder()
        if (order == null) {
            heading("Order not found")
            button("Back to orders") { go("Orders") }
            return
        }
        heading("Order details")
        val card = panel()
        text(order.optString("id"), card, 17f, green, true)
        text(date(order.optLong("created")), card)
        text("Status: " + order.optString("status"), card, 16f, dark, true)
        text("Delivery address", card, 14f, dark, true)
        text(order.optString("address"), card)
        text("Delivery preference: " + order.optString("deliverySlot", "As soon as possible"), card)
        if (order.optString("deliveryInstructions").isNotBlank()) text("Delivery instructions: " + order.optString("deliveryInstructions"), card)
        heading("Items")
        list(order.getJSONArray("items")).forEach { item ->
            val product = productMap[item.optString("id")]
            val itemCard = panel()
            if (product != null) photo(itemCard, product.optString("imageAsset"), 130, LinearLayout.LayoutParams.MATCH_PARENT)
            text(item.optString("name"), itemCard, 16f, dark, true)
            text("Quantity: " + item.optInt("quantity"), itemCard)
            text("Unit price: " + Pricing.money(item.optLong("price")), itemCard)
            text(item.optString("eta"), itemCard)
        }
        text("Subtotal: " + Pricing.money(order.optLong("subtotal")), content)
        text("Discount: " + Pricing.money(order.optLong("discount")), content)
        text("Delivery: " + Pricing.money(order.optLong("deliveryFee")), content)
        text("Platform fee: " + Pricing.money(order.optLong("platformFee")), content)
        text("Total: " + Pricing.money(order.optLong("total")), content, 21f, green, true)
        button("Open invoice") {
            go("Invoice")
        }
        button("Track order", content, false) {
            trackedOrderId = order.optString("id")
            go("Tracking")
        }
        button("Back to orders", content, false) { go("Orders") }
    }

    private fun invoicePage() {
        val order = selectedOrder()
        if (order == null) {
            heading("Invoice unavailable")
            button("Back to orders") { go("Orders") }
            return
        }
        heading("Order invoice")
        val sheet = panel()
        text("GRAM SETU", sheet, 24f, green, true)
        text("ORDER SUMMARY", sheet, 14f, dark, true)
        text("Order ID: " + order.optString("id"), sheet)
        text(date(order.optLong("created")), sheet)
        text("Status: " + order.optString("status"), sheet)
        text("Delivery preference: " + order.optString("deliverySlot", "As soon as possible"), sheet)
        if (order.optString("deliveryInstructions").isNotBlank()) text("Delivery instructions: " + order.optString("deliveryInstructions"), sheet)
        text("Bill to / Delivery address", sheet, 14f, dark, true)
        text(order.optString("address"), sheet)
        heading("Invoice line items")
        list(order.getJSONArray("items")).forEach { item ->
            text(item.optString("name") + " × " + item.optInt("quantity") + " — " +
                Pricing.money(item.optLong("price") * item.optInt("quantity")), content)
        }
        text("Subtotal: " + Pricing.money(order.optLong("subtotal")), content)
        text("Discount: " + Pricing.money(order.optLong("discount")), content)
        text("Delivery fee: " + Pricing.money(order.optLong("deliveryFee")), content)
        text("Platform fee: " + Pricing.money(order.optLong("platformFee")), content)
        text("Grand total: " + Pricing.money(order.optLong("total")), content, 22f, green, true)
        text("Payment method: Cash on Delivery", content)
        text("Order summary only — not a GST tax invoice or payment receipt.", content, 12f, grey)
        button("Share invoice") {
            val intent = Intent(Intent.ACTION_SEND).apply {
                type = "text/plain"
                putExtra(Intent.EXTRA_TEXT, invoice(order))
            }
            startActivity(Intent.createChooser(intent, "Share GRAM SETU invoice"))
        }
        button("Back to order details", content, false) { go("OrderDetails") }
    }

    private fun tracking() {
        val order = list(state.getJSONArray("orders"))
            .firstOrNull { it.optString("id") == trackedOrderId }
        heading("Order Tracking")
        if (order == null) {
            text("Order details are unavailable.")
            button("Back to orders") { go("Orders") }
            return
        }
        val status = order.optString("status", "PLACED").uppercase(Locale.ROOT)
        val activeStage = when (status) {
            "CONFIRMED" -> 1
            "PREPARING" -> 2
            "READY_FOR_DISPATCH" -> 3
            "OUT_FOR_DELIVERY" -> 4
            "DELIVERED" -> 5
            "CANCELLED" -> -1
            else -> 0
        }
        val card = panel()
        text("GRAM SETU  /  DELIVERY", card, 12f, green, true)
        text("Track your order", card, 23f, dark, true)
        text("Order ID  " + order.optString("id"), card, 12f, grey)
        text("Delivery to", card, 13f, grey, true)
        text(order.optString("address"), card, 15f, dark, true)

        val mapCard = panel()
        mapCard.setPadding(0, 0, 0, 0)
        val map = object : View(this) {
            private val road = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.WHITE
                strokeWidth = dp(12).toFloat()
                style = Paint.Style.STROKE
                strokeCap = Paint.Cap.ROUND
            }
            private val routePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.parseColor("#15975D")
                strokeWidth = dp(5).toFloat()
                style = Paint.Style.STROKE
                strokeCap = Paint.Cap.ROUND
            }
            private val dotPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
            override fun onDraw(canvas: Canvas) {
                super.onDraw(canvas)
                canvas.drawColor(Color.parseColor("#EAF3E9"))
                val w = width.toFloat()
                val h = height.toFloat()
                val roads = listOf(
                    Path().apply { moveTo(0f,h*.22f); lineTo(w*.35f,h*.30f); lineTo(w*.55f,h*.12f); lineTo(w,h*.18f) },
                    Path().apply { moveTo(0f,h*.72f); lineTo(w*.28f,h*.62f); lineTo(w*.62f,h*.78f); lineTo(w,h*.64f) },
                    Path().apply { moveTo(w*.18f,0f); lineTo(w*.30f,h*.42f); lineTo(w*.22f,h) },
                    Path().apply { moveTo(w*.78f,0f); lineTo(w*.68f,h*.40f); lineTo(w*.84f,h) }
                )
                roads.forEach { canvas.drawPath(it, road) }
                val route = Path().apply {
                    moveTo(w*.18f,h*.76f)
                    cubicTo(w*.30f,h*.52f,w*.55f,h*.82f,w*.64f,h*.48f)
                    cubicTo(w*.70f,h*.28f,w*.78f,h*.34f,w*.83f,h*.18f)
                }
                canvas.drawPath(route, routePaint)
                dotPaint.color = Color.parseColor("#075E3B")
                canvas.drawCircle(w*.18f,h*.76f,dp(12).toFloat(),dotPaint)
                dotPaint.color = Color.WHITE
                canvas.drawCircle(w*.18f,h*.76f,dp(5).toFloat(),dotPaint)
                dotPaint.color = Color.parseColor("#F59E0B")
                canvas.drawCircle(w*.83f,h*.18f,dp(12).toFloat(),dotPaint)
                dotPaint.color = Color.WHITE
                canvas.drawCircle(w*.83f,h*.18f,dp(5).toFloat(),dotPaint)
            }
        }
        mapCard.addView(map, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(190)
        ))
        val mapCaption = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(12), dp(10), dp(12), dp(10))
        }
        text("STORE", mapCaption, 10f, green, true)
        mapCaption.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f))
        text("DELIVERY ADDRESS", mapCaption, 10f, grey, true)
        mapCard.addView(mapCaption)

        if (status == "CANCELLED") {
            text("This order has been cancelled.", content, 15f, red, true)
        } else {
            text(
                if (status == "DELIVERED") "Your order has been delivered."
                else "Order status: " + status.replace('_', ' '),
                content, 15f, green, true
            )
            val stages = listOf("Order placed", "Order confirmed", "Preparing items", "Ready for dispatch", "Out for delivery", "Delivered")
            val timeline = panel()
            stages.forEachIndexed { index, stage ->
                val done = index <= activeStage
                val row = LinearLayout(this).apply {
                    orientation = LinearLayout.HORIZONTAL
                    gravity = Gravity.CENTER_VERTICAL
                    setPadding(dp(4), dp(8), dp(4), dp(8))
                }
                val marker = TextView(this).apply {
                    text = if (done) "●" else "○"
                    textSize = 19f
                    setTextColor(if (done) green else Color.LTGRAY)
                    gravity = Gravity.CENTER
                }
                row.addView(marker, LinearLayout.LayoutParams(dp(30), dp(30)))
                val stageText = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
                text(stage, stageText, 15f, if (done) dark else grey, done)
                if (index == activeStage) text("Current stage", stageText, 11f, green, true)
                row.addView(stageText, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
                timeline.addView(row)
            }
        }
        val note = panel()
        text("Live rider GPS", note, 15f, dark, true)
        text("This is a route preview, not a live map. Real-time rider movement will appear after dispatch and rider-location services are connected.", note, 12f, grey)
        button("Back to my orders") { go("Orders") }
    }
    private fun cancelOrder(orderId: String) {

        update(message = "Order cancelled") { data ->

            val order = list(
                data.getJSONArray("orders")
            ).first {

                it.getString("id") == orderId
            }

            require(order.getString("status") == "PLACED")

            val elapsed = System.currentTimeMillis() -
                order.getLong("created")

            require(elapsed in 0L..900000L) {
                "15-minute cancellation period ended."
            }

            val used = data.getJSONObject("stockUsed")

            list(
                order.getJSONArray("items")
            ).forEach { item ->

                val id = item.getString("id")

                used.put(
                    id,
                    used.getInt(id) -
                        item.getInt("quantity")
                )
            }

            order.put("status", "CANCELLED")

            notifyLocal(
                data,
                "Order cancelled: $orderId"
            )
        }
    }

    private fun invoice(order: JSONObject): String {

        return buildString {

            appendLine("GRAM SETU")

            appendLine("ORDER SUMMARY")

            appendLine("Not a tax invoice or payment receipt")

            appendLine()

            appendLine(order.getString("id"))

            appendLine(date(order.getLong("created")))

            appendLine(order.getString("status"))

            appendLine(order.getString("address"))

            appendLine()

            list(order.getJSONArray("items")).forEach { item ->

                appendLine(
                    item.getString("name") +
                        " × " + item.getInt("quantity") +
                        " = " +
                        Pricing.money(
                            item.getLong("price") *
                                item.getInt("quantity")
                        )
                )

                appendLine(
                    item.getString("delivery") +
                        " • " + item.getString("eta")
                )
            }

            appendLine()

            appendLine(
                "Subtotal: " +
                    Pricing.money(order.getLong("subtotal"))
            )

            appendLine(
                "Discount: " +
                    Pricing.money(order.getLong("discount"))
            )

            appendLine(
                "Delivery: " +
                    Pricing.money(order.getLong("deliveryFee"))
            )

            appendLine(
                "Platform: " +
                    Pricing.money(order.getLong("platformFee"))
            )

            appendLine(
                "Total: " +
                    Pricing.money(order.getLong("total"))
            )

            appendLine("Method: ${order.getString("payment")}")

            appendLine()

            appendLine("Payment method: Cash on Delivery")
        }
    }

    private fun requests() {

        heading("Request Any Product")

        text(
            "Create a local sourcing request. " +
                "No supplier is contacted."
        )

        button("+ New product request") {
            requestForm("")
        }

        heading("Request History")

        val requests = list(
            state.getJSONArray("requests")
        ).reversed()

        if (requests.isEmpty()) {
            text("No requests created yet.")
        }

        requests.forEach { request ->

            val box = panel()

            text(
                request.getString("name"),
                box,
                18f,
                dark,
                true
            )

            text(request.getString("id"), box)

            text(
                "Quantity: ${request.getString("quantity")}",
                box
            )

            text(
                "Request status: ${request.getString("status")}",
                box,
                15f,
                green,
                true
            )

            text(
                "Estimated sourcing time: 2–7 days after confirmation",
                box
            )

            text(
                request.optString("specifications"),
                box
            )

            val stages = listOf(
                "Request Submitted",
                "Finding Supplier",
                "Supplier Found",
                "Price Confirmation Pending",
                "Confirmed",
                "Procurement in Progress",
                "Dispatched",
                "Delivered"
            )

            val current = stages.indexOf(
                request.getString("status")
            )

            text("Status updates appear when the request is reviewed and confirmed.", box, 12f, grey)
            button("View request details", box, false) {
                selectedRequestId = request.optString("id")
                go("RequestDetails")
            }
        }
    }

    private fun requestDetails() {
        val request = list(state.getJSONArray("requests"))
            .firstOrNull { it.optString("id") == selectedRequestId }
        if (request == null) {
            heading("Request not found")
            button("Back to requests") { go("Requests") }
            return
        }
        heading("Product request details")
        val card = panel()
        text(request.optString("name"), card, 21f, dark, true)
        text("Request ID: " + request.optString("id"), card, 12f, green, true)
        text("Quantity: " + request.optString("quantity"), card)
        text("Preferred brand: " + request.optString("brand", "No preference"), card)
        text("Product URL: " + request.optString("url", "Not provided"), card)
        text("Specifications", card, 15f, dark, true)
        text(request.optString("specifications"), card)
        text("Additional notes", card, 15f, dark, true)
        text(request.optString("notes"), card)
        text("Current status: " + request.optString("status"), card, 15f, green, true)
        text("This request is saved on this device. No supplier has been contacted from the app.", card, 12f, grey)
        button("Back to request history", content, false) { go("Requests") }
    }

    private fun requestForm(initial: String) {

        form(
            "Request Any Product",

            linkedMapOf(
                "name" to "Product name",
                "brand" to "Preferred brand (optional)",
                "url" to "Product URL (optional)",
                "quantity" to "Quantity",
                "specifications" to "Specifications",
                "notes" to "Additional notes"
            ),

            JSONObject()
                .put("name", initial)
                .put("quantity", "1")

        ) { result ->

            require(result.optString("name").isNotBlank()) {
                "Enter product name."
            }

            require(
                (result.optString("quantity").toIntOrNull()
                    ?: 0) in 1..10000
            ) {
                "Enter a valid quantity."
            }

            val id = "GSR-" + UUID.randomUUID()

            result.put("id", id)

            result.put("status", "Request Submitted")

            result.put("created", System.currentTimeMillis())

            update(
                "Requests",
                "Request saved locally: $id"
            ) {

                it.getJSONArray("requests").put(result)

                notifyLocal(
                    it,
                    "Local product request submitted: $id"
                )
            }
        }
    }

    private fun wallet() {
        heading("My Wallet")
        val balance = state.optLong("walletBalance", 0L)
        val hero = panel(true)
        text("AVAILABLE BALANCE", hero, 11f, Color.WHITE, true)
        text(Pricing.money(balance), hero, 30f, Color.WHITE, true)
        text("GRAM SETU wallet", hero, 13f, Color.WHITE)
        val info = panel()
        text("Wallet services", info, 17f, dark, true)
        text("Your wallet screen is ready. Online top-ups, refunds and wallet payments are not connected in this build, so no real balance or transaction is being claimed.", info, 13f, grey)
        heading("Recent transactions")
        val transactions = state.optJSONArray("walletTransactions") ?: JSONArray()
        if (transactions.length() == 0) {
            val empty = panel()
            text("No transactions yet", empty, 16f, dark, true)
            text("Wallet credits and refunds will appear here when wallet services are enabled.", empty, 12f, grey)
        } else {
            List(transactions.length()) { transactions.optJSONObject(it) }
                .filterNotNull().reversed().forEach { transaction ->
                    val row = panel()
                    text(transaction.optString("title"), row, 14f, dark, true)
                    text(transaction.optString("date"), row, 11f, grey)
                    text(transaction.optString("amount"), row, 15f, green, true)
                }
        }
        button("Back to home", content, false) { go("Home") }
    }

    private fun profile() {

        val profile = state.getJSONObject("profile")

        heading("My Account")

        val hero = panel()
        text(
            profile.optString("name").ifBlank { "Welcome to GRAM SETU" },
            hero, 22f, green, true
        )
        text(
            profile.optString("mobile").ifBlank { "Add your mobile number" },
            hero, 14f, grey
        )
        if (profile.optString("email").isNotBlank()) {
            text(profile.optString("email"), hero, 13f, grey)
        }

        button("Edit personal details", hero) {

            form(
                "Customer profile",

                linkedMapOf(
                    "name" to "Full name",
                    "mobile" to "Mobile number",
                    "email" to "Email (optional)"
                ),

                profile

            ) { result ->

                require(result.optString("name").isNotBlank()) {
                    "Enter your name."
                }

                require(
                    result.optString("mobile")
                        .matches(Regex("[6-9][0-9]{9}"))
                ) {
                    "Enter a valid mobile number."
                }

                update(message = "Profile saved") {

                    it.put("profile", result)
                }
            }
        }

        profileSection("SHOPPING", listOf(
            "My Orders" to "Orders",
            "Saved Addresses" to "Addresses",
            "My Wishlist" to "Wishlist",
            "Saved for Later" to "SavedItems",
            "My Product Requests" to "Requests"
        ))
        profileSection("WALLET & OFFERS", listOf(
            "My Wallet" to "Wallet",
            "Coupons and Offers" to "Coupons",
            "Notifications" to "Notifications"
        ))
        profileSection("HELP & INFORMATION", listOf(
            "Help and Support" to "Support",
            "Frequently Asked Questions" to "FAQ",
            "Privacy and Terms" to "Privacy"
        ))

        button("Delete local account data", content, false) {

            confirm(
                "Delete profile, cart, addresses, orders, " +
                    "wishlist, requests and support history?"
            ) {

                update("Home", "Local data deleted") { data ->

                    val newState = emptyState()

                    data.keys().asSequence()
                        .toList()
                        .forEach {
                            data.remove(it)
                        }

                    newState.keys().forEach { key ->
                        data.put(key, newState.get(key))
                    }

                    activeCoupon = ""
                }
            }
        }

        text(
            "GRAM SETU • Everyday shopping, made simple",
            content,
            12f,
            grey
        )
    }

    private fun profileSection(title: String, entries: List<Pair<String, String>>) {
        val card = panel()
        text(title, card, 12f, grey, true)
        entries.forEach { (label, destination) ->
            val item = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(4), dp(12), dp(4), dp(12))
                isClickable = true
                isFocusable = true
                setOnClickListener {
                    if (destination == "Addresses") addressReturn = "Profile"
                    go(destination)
                }
            }
            TextView(this).apply {
                text = label
                textSize = 15f
                setTextColor(dark)
                setTypeface(null, Typeface.BOLD)
                item.addView(this, LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f))
            }
            TextView(this).apply {
                text = "›"
                textSize = 24f
                setTextColor(grey)
                item.addView(this)
            }
            card.addView(item)
            View(this).apply {
                setBackgroundColor(Color.parseColor("#EDF2EE"))
                card.addView(this, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, dp(1)))
            }
        }
    }

    private fun privacyPage() {
        heading("Privacy and Account")
        val card = panel()
        text("Your information", card, 19f, dark, true)
        text("Your profile, cart, saved addresses, orders, wishlist, product requests and support tickets are stored on this device in the current app build.", card)
        text("Payments", card, 16f, dark, true)
        text("Cash on Delivery is the available checkout method. No online payment processor is connected.", card)
        text("Location", card, 16f, dark, true)
        text("Location permission is used only when you request device location. A GPS reading does not automatically create a verified postal address.", card)
        text("Sharing", card, 16f, dark, true)
        text("Sharing an order summary or invoice text may disclose the order and address details shown in it.", card)
        text("Data control", card, 16f, dark, true)
        text("You can delete locally stored account data from your Profile page. This cannot delete data already shared outside this device.", card)
        button("Back to profile", content, false) { go("Profile") }
    }

    private fun coupons() {

        heading("Coupons and Offers")

        val offers = linkedMapOf(

            "WELCOME10" to
                "10% off • ₹199 minimum • Up to ₹100",

            "GRAM20" to
                "20% off • ₹499 minimum • Up to ₹150",

            "FIRSTORDER" to
                "15% off • ₹299 minimum • First order",

            "SAVE50" to
                "₹50 off • ₹399 minimum"
        )

        offers.forEach { (code, description) ->

            val box = panel()

            text(code, box, 19f, green, true)

            text(description, box)

            button("View offer details", box, false) {
                selectedCouponCode = code
                go("CouponDetails")
            }

            val uses = list(
                state.getJSONArray("orders")
            ).count {

                it.optString("coupon") == code &&
                    it.optString("status") != "CANCELLED"
            }

            text("Used: $uses times", box)

            text("Expires: 31 December 2030", box)

            button("Apply to cart", box) {

                try {

                    calculateBill(state, code)

                    activeCoupon = code

                    go("Cart")

                } catch (e: Exception) {

                    toast(e.message ?: "Coupon not applicable.")
                }
            }
        }
    }

    private fun couponDetails() {
        val code = selectedCouponCode
        val description = when (code) {
            "WELCOME10" -> "10% off • ₹199 minimum order • Maximum discount ₹100"
            "GRAM20" -> "20% off • ₹499 minimum order • Maximum discount ₹150"
            "FIRSTORDER" -> "15% off • ₹299 minimum order • First order only"
            "SAVE50" -> "₹50 off • ₹399 minimum order"
            else -> "Offer details are unavailable."
        }
        heading("Offer details")
        val card = panel()
        text(code, card, 23f, green, true)
        text(description, card, 15f, dark)
        text("Valid until 31 December 2030. Coupon eligibility and usage limits are checked at checkout.", card, 13f, grey)
        button("Apply coupon") {
            try {
                calculateBill(state, code)
                activeCoupon = code
                go("Cart")
            } catch (e: Exception) {
                toast(e.message ?: "Coupon not applicable.")
            }
        }
        button("Back to offers", content, false) { go("Coupons") }
    }

    private fun notifyLocal(
        data: JSONObject,
        message: String
    ) {
        data.getJSONArray("notifications").put(
            JSONObject()
                .put("message", message)
                .put("time", System.currentTimeMillis())
        )
        val permissionGranted = Build.VERSION.SDK_INT < 33 ||
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) ==
                PackageManager.PERMISSION_GRANTED
        if (permissionGranted) {
            val notification = NotificationCompat.Builder(this, "gram_setu_updates")
                .setSmallIcon(R.drawable.ic_gramsetu)
                .setContentTitle("GRAM SETU")
                .setContentText(message)
                .setStyle(NotificationCompat.BigTextStyle().bigText(message))
                .setAutoCancel(true)
                .setPriority(NotificationCompat.PRIORITY_DEFAULT)
                .build()
            getSystemService(NotificationManager::class.java).notify(
                (System.currentTimeMillis() % Int.MAX_VALUE).toInt(), notification
            )
        }
    }

    private fun notifications() {

        heading("Notifications")

        val messages = list(
            state.getJSONArray("notifications")
        ).reversed()

        if (messages.isEmpty()) {

            text("No notifications yet.")
        }

        messages.forEach { item ->

            val box = panel()

            text(item.getString("message"), box, 15f, dark, true)
            text(date(item.getLong("time")), box)
            button("View notification", box, false) {
                selectedNotificationMessage = item.optString("message")
                selectedNotificationTime = item.optLong("time")
                go("NotificationDetails")
            }
        }

        button("Clear notifications", content, false) {

            update {
                it.put("notifications", JSONArray())
            }
        }
    }

    private fun notificationDetails() {
        heading("Notification details")
        val card = panel()
        text(selectedNotificationMessage, card, 19f, dark, true)
        if (selectedNotificationTime > 0L) text(date(selectedNotificationTime), card, 13f, grey)
        text("This notification is stored locally on this device.", card, 12f, grey)
        button("Back to notifications", content, false) { go("Notifications") }
    }

    private fun support() {
        heading("Help and Support")
        val intro = panel()
        text("How can we help?", intro, 21f, dark, true)
        text("Browse help topics or create a support request.", intro, 13f, grey)
        button("Browse frequently asked questions", intro) { go("FAQ") }
        button("Create support ticket", intro, false) { ticketForm("") }
        heading("Your support tickets")
        val tickets = list(state.getJSONArray("tickets")).reversed()
        if (tickets.isEmpty()) text("No support tickets yet.")
        tickets.forEach { ticket ->
            val box = panel()
            text(ticket.optString("id"), box, 13f, green, true)
            text(ticket.optString("issue"), box, 16f, dark, true)
            text("Created " + date(ticket.optLong("created", System.currentTimeMillis())), box, 12f, grey)
            button("View ticket", box, false) {
                selectedTicketId = ticket.optString("id")
                go("TicketDetails")
            }
        }
    }

    private fun faq() {
        heading("Frequently Asked Questions")
        val faqs = listOf(
            "How do I place an order?" to "Add products to your cart, choose a delivery address and place the order using Cash on Delivery.",
            "Where can I see my order?" to "Open Profile, then My Orders. Select an order to view its details and order summary.",
            "Can I cancel an order?" to "The current customer app allows cancellation within 15 minutes of placing an order.",
            "Which payment methods are supported?" to "Cash on Delivery is the available checkout method. Online payment is not connected.",
            "Can I request an item that is not listed?" to "Use Request Any Product to save the product name, quantity and specifications.",
            "Is live rider tracking available?" to "Live rider location and dispatch integration are not connected."
        )
        faqs.forEach { (question, answer) ->
            val box = panel()
            text(question, box, 16f, dark, true)
            text(answer, box, 14f, grey)
        }
        button("Contact support", content, false) { go("Support") }
    }

    private fun ticketDetails() {
        val ticket = list(state.getJSONArray("tickets"))
            .firstOrNull { it.optString("id") == selectedTicketId }
        if (ticket == null) {
            heading("Ticket not found")
            button("Back to support") { go("Support") }
            return
        }
        heading("Support ticket")
        val box = panel()
        text(ticket.optString("id"), box, 14f, green, true)
        text(ticket.optString("issue"), box, 19f, dark, true)
        text(ticket.optString("description"), box)
        text("Order reference: " + ticket.optString("order", "Not provided"), box)
        text("Status: Saved locally — awaiting support integration", box, 13f, grey)
        button("Back to support", content, false) { go("Support") }
    }

    private fun ticketForm(orderId: String) {

        form(
            "Support ticket",

            linkedMapOf(
                "order" to "Order ID (optional)",
                "issue" to "Issue: missing, damaged, refund, other",
                "description" to "Describe the problem"
            ),

            JSONObject().put("order", orderId)

        ) { result ->

            require(result.optString("issue").isNotBlank())

            require(
                result.optString("description").isNotBlank()
            ) {
                "Describe your issue."
            }

            result.put("id", "GST-" + UUID.randomUUID())
            result.put("created", System.currentTimeMillis())

            update("Support", "Ticket saved locally") {
                it.getJSONArray("tickets").put(result)
                notifyLocal(it, "Support ticket created: " + result.optString("id"))
            }
        }
    }

    private fun form(
        title: String,
        fields: LinkedHashMap<String, String>,
        existing: JSONObject,
        submit: (JSONObject) -> Unit
    ) {
        formTitle = title
        formReturnPage = page
        pageHistory.add(page)
        formFields = LinkedHashMap(fields)
        formExisting = JSONObject(existing.toString())
        formSubmit = submit
        page = "Form"
        render()
    }

    private fun formPage() {
        heading(formTitle)
        text("Enter the details below. Required fields are validated before saving.", content, 13f, grey)
        val inputs = linkedMapOf<String, EditText>()
        formFields.forEach { (key, label) ->
            text(label, content, 13f, dark, true)
            val input = EditText(this).apply {
                hint = label
                setText(formExisting.optString(key, ""))
                setSingleLine(key !in listOf("specifications", "notes", "description", "landmark"))
                if (key in listOf("mobile", "quantity", "pincode")) {
                    inputType = InputType.TYPE_CLASS_NUMBER
                } else if (key in listOf("email")) {
                    inputType = InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS
                } else if (key in listOf("url")) {
                    inputType = InputType.TYPE_TEXT_VARIATION_URI
                }
                minHeight = dp(52)
                setPadding(dp(12), dp(8), dp(12), dp(8))
                background = GradientDrawable().apply {
                    setColor(Color.WHITE)
                    cornerRadius = dp(12).toFloat()
                    setStroke(dp(1), Color.parseColor("#DCE8E0"))
                }
            }
            val params = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
            params.setMargins(0, dp(3), 0, dp(10))
            content.addView(input, params)
            inputs[key] = input
        }
        button("Save and continue") {
            try {
                val result = JSONObject()
                inputs.forEach { (key, field) ->
                    result.put(key, field.text.toString().trim())
                }
                if (pageHistory.lastOrNull() == formReturnPage) pageHistory.removeAt(pageHistory.lastIndex)
                page = formReturnPage
                formSubmit?.invoke(result)
            } catch (e: Exception) {
                page = "Form"
                toast(e.message ?: "Check your information.")
            }
        }
        button("Cancel", content, false) {
            formSubmit = null
            if (pageHistory.lastOrNull() == formReturnPage) pageHistory.removeAt(pageHistory.lastIndex)
            page = formReturnPage
            render()
        }
    }

    private fun select(
        title: String,
        options: List<String>,
        callback: (String) -> Unit
    ) {
        selectTitle = title
        selectOptions = options
        selectReturnPage = page
        pageHistory.add(page)
        selectCallback = callback
        page = "Select"
        render()
    }

    private fun selectPage() {
        heading(selectTitle)
        selectOptions.forEach { option ->
            button(option) {
                val callback = selectCallback
                val destination = selectReturnPage
                selectCallback = null
                if (pageHistory.lastOrNull() == destination) pageHistory.removeAt(pageHistory.lastIndex)
                page = destination
                callback?.invoke(option)
                render()
            }
        }
        button("Cancel", content, false) {
            selectCallback = null
            if (pageHistory.lastOrNull() == selectReturnPage) pageHistory.removeAt(pageHistory.lastIndex)
            page = selectReturnPage
            render()
        }
    }

    private fun confirm(
        title: String,
        action: () -> Unit
    ) {

        AlertDialog.Builder(this)

            .setMessage(title)

            .setNegativeButton("No", null)

            .setPositiveButton("Yes") { _, _ ->
                action()
            }

            .show()
    }

    private fun list(array: JSONArray): List<JSONObject> {

        return List(array.length()) {
            array.getJSONObject(it)
        }
    }

    private fun jsonArray(
        values: List<JSONObject>
    ): JSONArray {

        val result = JSONArray()

        values.forEach {
            result.put(it)
        }

        return result
    }

    private fun date(time: Long): String {

        return DateFormat.getDateTimeInstance(
            DateFormat.MEDIUM,
            DateFormat.SHORT
        ).format(Date(time))
    }

    private fun dp(value: Int): Int {

        return (value * resources.displayMetrics.density)
            .toInt()
    }

    private fun categoryImage(name: String): String {
        return "catalog/categories/" + categorySlug(name) + ".jpg"
    }

    private fun categorySlug(value: String): String {
        return java.security.MessageDigest.getInstance("SHA-1")
            .digest(value.toByteArray(Charsets.UTF_8))
            .take(6).joinToString("") { "%02x".format(it.toInt() and 0xff) }
    }

    private fun photo(parent: LinearLayout, assetPath: String, height: Int, width: Int): ImageView {
        val image = ImageView(this).apply {
            scaleType = ImageView.ScaleType.CENTER_CROP
            setBackgroundResource(R.drawable.card)
            clipToOutline = true
            contentDescription = "Catalogue product photograph"
            setImageResource(android.R.drawable.ic_menu_gallery)
        }
        val params = LinearLayout.LayoutParams(width, dp(height))
        params.setMargins(0, dp(4), 0, dp(10))
        parent.addView(image, params)
        if (assetPath.isNotBlank()) {
            val cached = imageCache.get(assetPath)
            if (cached != null) {
                image.setImageBitmap(cached)
            } else {
                imageExecutor.execute {
                    try {
                        val bitmap = assets.open(assetPath).use { BitmapFactory.decodeStream(it) }
                        if (bitmap != null) {
                            imageCache.put(assetPath, bitmap)
                            runOnUiThread {
                                if (image.isAttachedToWindow) image.setImageBitmap(imageCache.get(assetPath) ?: bitmap)
                            }
                        }
                    } catch (_: Exception) {
                        runOnUiThread {
                            if (image.isAttachedToWindow) image.setImageResource(android.R.drawable.ic_menu_report_image)
                        }
                    }
                }
            }
        }
        return image
    }

    private fun panel(
        banner: Boolean = false,
        parent: LinearLayout = content,
        compact: Boolean = false
    ): LinearLayout {

        val box = LinearLayout(this).apply {

            orientation = LinearLayout.VERTICAL

            setBackgroundResource(
                if (banner)
                    R.drawable.banner
                else
                    R.drawable.card
            )

            val padding = dp(if (banner) 20 else 15)

            setPadding(
                padding, padding,
                padding, padding
            )
        }

        val params = if (compact) {
            LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
        } else {
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            )
        }

        params.setMargins(dp(4), dp(5), dp(4), dp(7))
        parent.addView(box, params)

        return box
    }

    private fun heading(value: String) {

        text(value, content, 21f, dark, true).apply {

            setPadding(0, dp(18), 0, dp(10))
        }
    }

    private fun text(
        value: String,
        parent: LinearLayout = content,
        size: Float = 14f,
        colour: Int = grey,
        bold: Boolean = false
    ): TextView {

        val result = TextView(this).apply {

            text = value

            textSize = size

            setTextColor(colour)

            if (bold) {

                setTypeface(null, Typeface.BOLD)
            }

            setPadding(0, dp(4), 0, dp(5))

            setLineSpacing(dp(2).toFloat(), 1f)
        }

        parent.addView(result)

        return result
    }

    private fun button(
        value: String,
        parent: LinearLayout = content,
        primary: Boolean = true,
        action: () -> Unit
    ) {

        val item = Button(this).apply {

            text = value

            isAllCaps = false

            textSize = 14f

            minHeight = dp(48)

            gravity = Gravity.CENTER

            backgroundTintList = null

            background = GradientDrawable().apply {

                cornerRadius = dp(13).toFloat()

                setColor(
                    if (primary)
                        green
                    else
                        Color.parseColor("#E9F6EE")
                )
            }

            setTextColor(
                if (primary) Color.WHITE else green
            )

            setPadding(dp(12), dp(9), dp(12), dp(9))

            setOnClickListener {
                action()
            }
        }

        val params = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        )

        params.setMargins(0, dp(5), 0, dp(5))

        parent.addView(item, params)
    }

    private fun toast(message: String) {

        Toast.makeText(
            this,
            message,
            Toast.LENGTH_SHORT
        ).show()
    }
}
''')

print("Android source project generated.")
print("Application: GRAM SETU")
print("Package: in.gramsetu.customer")
print("Catalog records:", len(products))
print("Category photography is bundled for offline catalogue display.")
