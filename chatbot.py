# ================================
# تثبيت المكتبات
# ================================
!pip install gradio --quiet
import gradio as gr
import json
import time
import re
import os
from datetime import datetime

# ================================
# تهيئة المتغيرات العالمية
# ================================
furniture = {}
colours = {}
materials = {}
commands = {}
first_message = True  # متغير لتتبع أول رسالة

# ================================
# فحص واصلاح هيكل البيانات
# ================================
print("🔍 فحص وإصلاح هيكل البيانات...")

def fix_data_structure():
    """إصلاح هيكل البيانات ليتناسب مع النظام"""
    global furniture, colours, materials
    
    # إصلاح هيكل الأثاث
    if isinstance(furniture, dict):
        print("✅ هيكل الأثاث صحيح")
        # التأكد من أن كل عنصر له models
        for item in furniture:
            if "models" not in furniture[item]:
                furniture[item]["models"] = []
            else:
                # التأكد من أن كل موديل له available_colors
                for model in furniture[item]["models"]:
                    if "available_colors" not in model:
                        model["available_colors"] = []
    else:
        print("❌ هيكل الأثاث غير صحيح")
        furniture = {}
    
    # إصلاح هيكل الألوان
    if isinstance(colours, dict):
        print("✅ هيكل الألوان صحيح")
    else:
        print("❌ هيكل الألوان غير صحيح")
        colours = {}
    
    # إصلاح هيكل المواد (إذا كان موجوداً)
    try:
        if isinstance(materials, dict):
            print("✅ هيكل المواد صحيح")
        else:
            print("❌ هيكل المواد غير صحيح")
            materials = {}
    except NameError:
        print("⚠️ المواد غير معرفة، سيتم تهيئتها")
        materials = {}

# ================================
# قراءة البيانات من الملفات
# ================================
def load_data():
    """تحميل البيانات من الملفات فقط"""
    global commands, colours, furniture, materials
    
    print("\n📥 جاري تحميل البيانات من الملفات...")
    
    # تحميل Furniture.txt
    try:
        if os.path.exists("/content/Furniture.txt"):
            with open("/content/Furniture.txt", "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    raise ValueError("ملف Furniture.txt فارغ")
                
                furniture = json.loads(content)
                print("✅ تم تحميل Furniture.txt بنجاح")
                print(f"   - عدد العناصر: {len(furniture)}")
                print(f"   - العناصر: {list(furniture.keys())}")
                
        else:
            raise FileNotFoundError("ملف Furniture.txt غير موجود")
    except Exception as e:
        print(f"❌ خطأ في تحميل Furniture.txt: {e}")
        furniture = {}

    # تحميل Colours.txt
    try:
        if os.path.exists("/content/Colours.txt"):
            with open("/content/Colours.txt", "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    raise ValueError("ملف Colours.txt فارغ")
                
                colours = json.loads(content)
                print("✅ تم تحميل Colours.txt بنجاح")
                print(f"   - عدد الألوان: {len(colours)}")
        else:
            raise FileNotFoundError("ملف Colours.txt غير موجود")
    except Exception as e:
        print(f"❌ خطأ في تحميل Colours.txt: {e}")
        colours = {}

    # إصلاح هيكل البيانات
    fix_data_structure()
    
    # التحقق من البيانات الأساسية
    if furniture and colours:
        print(f"\n🎉 النظام جاهز للعمل!")
        print(f"📊 الإحصائيات: {len(furniture)} أثاث، {len(colours)} لون")
    else:
        print(f"\n⚠️ تحذير: بعض البيانات الأساسية مفقودة!")

# تحميل البيانات أول مرة
load_data()

# ================================
# نظام الذاكرة
# ================================
class MemorySystem:
    def __init__(self):
        self.conversation_history = []
        self.added_items = []
        self.user_name = None
        
    def add_to_history(self, role, content):
        """إضافة رسالة لتاريخ المحادثة"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def add_furniture(self, item, color=None, material=None):
        """إضافة قطعة أثاث للذاكرة"""
        furniture_item = {
            "item": item,
            "color": color,
            "material": material,
            "timestamp": datetime.now().isoformat()
        }
        self.added_items.append(furniture_item)
        print(f"✅ تم إضافة {item} باللون {color} للذاكرة")
    
    def remove_furniture(self, item):
        """إزالة قطعة أثاث من الذاكرة"""
        self.added_items = [f for f in self.added_items if f["item"] != item]
        print(f"✅ تم حذف {item} من الذاكرة")
    
    def get_added_items(self):
        """الحصول على القطع المضافة"""
        return self.added_items.copy()
    
    def get_conversation_count(self):
        """الحصول على عدد المرات التي تحدث فيها المستخدم"""
        return len([msg for msg in self.conversation_history if msg["role"] == "user"])

# إنشاء نظام الذاكرة
memory_system = MemorySystem()

# ================================
# حالة الجلسة
# ================================
session_state = {
    "pending_action": None, 
    "pending_item": None,
    "pending_color": None
}

# ================================
# دوال مساعدة محسنة
# ================================
def normalize_text(text):
    """تطبيع النص"""
    if not text:
        return ""
        
    replacements = {
        'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ة': 'ه',
        'ضيف': 'اضف', 'عاوز': 'عايز', 'ابغى': 'عايز', 'اريد': 'عايز', 'نبي': 'عايز',
        'احذف': 'امسح', 'شيل': 'امسح', 'حذف': 'امسح',
        'الوان': 'الوان', 'الالوان': 'الوان', 'لون': 'الوان', 'ألوان': 'الوان',
        'اثاث': 'اثاث', 'الأثاث': 'اثاث', 'قطع': 'اثاث',
        'موديلات': 'موديلات', 'عرض': 'عرض',
        'كرسى': 'كرسي', 'ترابيزه': 'ترابيزة', 'تربيزه': 'ترابيزة', 'تربيزه': 'ترابيزة',
        'بيضاء': 'ابيض', 'حمراء': 'احمر', 'خضراء': 'اخضر', 'زرقاء': 'ازرق', 'سوداء': 'اسود',
        'صفراء': 'اصفر', 'رماديه': 'رمادي', 'بنيي': 'بني', 'ورديه': 'وردي', 'ذهبية': 'ذهبي',
        'برتقاليه': 'برتقالي', 'بيجيه': 'بيج'
    }
    text = text.lower().strip()
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def detect_furniture(text):
    """اكتشاف نوع الأثاث من النص"""
    if not text or not furniture:
        return None
        
    normalized_text = normalize_text(text)
    
    # البحث المباشر في الأثاث
    for item in furniture.keys():
        if item in normalized_text:
            return item
    
    # البحث بالمرادفات
    furniture_synonyms = {
        'كنبه': 'كنبة', 'كنب': 'كنبة', 'أريكة': 'كنبة', 'سوفا': 'كنبة', 'كنبيه': 'كنبة',
        'كراسي': 'كرسي', 'مقعد': 'كرسي', 'كورسي': 'كرسي', 'كرسى': 'كرسي',
        'منضده': 'ترابيزة', 'طاوله': 'ترابيزة', 'طاولة': 'ترابيزة', 'ترابيزه': 'ترابيزة',
        'تربيزه': 'ترابيزة', 'تربيزه': 'ترابيزة', 'تافله': 'ترابيزة', 'منضدة': 'ترابيزة'
    }
    
    for synonym, actual in furniture_synonyms.items():
        if synonym in normalized_text:
            return actual
    
    return None

def detect_color(text):
    """اكتشاف اللون من النص"""
    if not text or not colours:
        return None
        
    normalized_text = normalize_text(text)
    
    # البحث في مفاتيح الألوان
    for color_key in colours.keys():
        normalized_color_key = normalize_text(color_key)
        if normalized_color_key in normalized_text:
            return color_key
    
    # البحث في قيم الألوان إذا كانت نصية
    for color_key, color_value in colours.items():
        if isinstance(color_value, str):
            normalized_color_value = normalize_text(color_value)
            if normalized_color_value in normalized_text:
                return color_key
    
    # البحث المباشر في النص للألوان الشائعة
    common_colors = ['احمر', 'اخضر', 'ازرق', 'اسود', 'ابيض', 'رمادي', 'بني', 'وردي', 'ذهبي', 'بيج', 'برتقالي', 'اصفر']
    for color in common_colors:
        if color in normalized_text:
            return color
    
    return None

def detect_intent(user_input):
    """تحليل النية من النص المدخل"""
    if not user_input:
        return "unknown"
        
    text = normalize_text(user_input)
    
    # تحسين اكتشاف النوايا
    view_memory_keywords = [
        'ضفت', 'ضيفنا', 'اللى ضفت', 'المضاف', 'اللي ضفت', 
        'اللى اضفتها', 'الاضافات', 'المضافة', 'اضافاتي',
        'اللى انا ضفته', 'اللى انا اضفته', 'قطعى', 'قطعيا'
    ]
    
    # اختبار كل كلمة مفتاحية
    for keyword in view_memory_keywords:
        if keyword in text:
            return "view_memory"
    
    if any(word in text for word in ['اضف', 'عايز اضف', 'ابغى اضف', 'اريد اضف', 'نبي اضف']):
        return "add_item"
    elif any(word in text for word in ['امسح', 'احذف', 'شيل', 'حذف']):
        return "remove_item"
    elif any(word in text for word in ['الوان', 'الالوان', 'لون', 'ألوان']):
        return "show_colors"
    elif any(word in text for word in ['اثاث', 'موديلات', 'عرض']):
        return "show_furniture"
    elif any(word in text for word in ['مساعدة', 'مساعده', 'help', 'ايخدم', 'خدمات']):
        return "help"
    else:
        return "unknown"

def get_available_colors(item):
    """الحصول على الألوان المتاحة لقطعة أثاث"""
    if item not in furniture:
        return []
    
    available_colors = []
    for model in furniture[item].get("models", []):
        colors = model.get("available_colors", [])
        available_colors.extend(colors)
    
    return list(set(available_colors))

def get_welcome_message():
    """رسالة ترحيب تفاعلية"""
    current_time = datetime.now().hour
    if 5 <= current_time < 12:
        greeting = "صباح الخير! ☀️"
    elif 12 <= current_time < 18:
        greeting = "مساء الخير! 🌞"
    else:
        greeting = "مساء الخير! 🌙"
    
    welcome_msg = f"{greeting}\n\n"
    welcome_msg += "🎉 **أهلاً وسهلاً! أنا مساعد الأثاث الذكي** 🪑\n\n"
    welcome_msg += "**أقدر أساعدك في:**\n"
    welcome_msg += "• 🛋️ إضافة قطع أثاث جديدة\n"
    welcome_msg += "• 🎨 استعراض الألوان المتاحة\n" 
    welcome_msg += "• 📋 إدارة القائمة الخاصة بك\n"
    welcome_msg += "• 🔍 استكشاف الموديلات المختلفة\n\n"
    welcome_msg += "**جرب تقولي:**\n"
    welcome_msg += "• 'أضف كنبة حمراء' 🛋️\n"
    welcome_msg += "• 'عرض الألوان للكرسي' 🎨\n"
    welcome_msg += "• 'شوف اللى ضفته' 📝\n"
    welcome_msg += "• 'عرض الأثاث' 🔍\n\n"
    welcome_msg += "**أقدر أساعدك في إيه النهاردة؟** 😊"
    
    return welcome_msg

def get_follow_up_message():
    """رسالة متابعة بعد كل رد"""
    messages = [
        "🪑 **هل تريد مساعدة في شيء آخر؟**\n• أضف قطعة جديدة\n• شوف الألوان\n• اعرض اللى ضفته\n• استعرض الأثاث المتاح",
        
        "🎯 **ماذا تريد أن تفعل الآن؟**\n• أضف أثاث 🛋️\n• استعرض الألوان 🎨\n• شوف القائمة 📋\n• اعرض المتاح 🔍",
        
        "💫 **هل تحتاج مساعدة في:**\n• اختيار أثاث جديد\n• رؤية الألوان المتاحة\n• إدارة قائمتك\n• استكشاف الخيارات",
        
        "🚀 **لنكمل! اختر ما تريد:**\n• إضافة قطعة 🪑\n• الألوان 🎨\n• القائمة 📝\n• المعرض 🔎",
        
        "✨ **ما هو التالي؟**\n• أثاث جديد؟ 🛋️\n• استعراض ألوان؟ 🎨\n• مراجعة القائمة؟ 📋\n• تصفح المتاح？ 🔍"
    ]
    
    return messages[memory_system.get_conversation_count() % len(messages)]

# ================================
# دالة الرد المحسنة - مع تفاعل أكثر
# ================================
def chatbot_response(user_input):
    global session_state, first_message
    
    if not user_input:
        return "🤔 لم أتلقى أي رسالة..."
    
    text = user_input.strip()
    
    # التحقق من وجود البيانات الأساسية
    if not furniture:
        return "❌ لا توجد بيانات للأثاث. تأكد من ملف Furniture.txt"
    
    # إضافة للمحادثة في الذاكرة
    memory_system.add_to_history("user", text)
    
    # اكتشاف العناصر
    try:
        item = detect_furniture(text)
        color = detect_color(text)
        intent = detect_intent(text)
            
    except Exception as e:
        return "🤔 حدث خطأ في معالجة طلبك"
    
    # --------- حالة انتظار اللون (هذا يجب أن يكون الأول) ----------
    if session_state["pending_action"] == "awaiting_color":
        pending_item = session_state["pending_item"]
        
        if color:  # إذا تم اكتشاف لون في الرسالة
            available_colors = get_available_colors(pending_item)
            
            # تطبيع اللون المكتشف مع الألوان المتاحة
            normalized_color = normalize_text(color)
            available_colors_normalized = [normalize_text(c) for c in available_colors]
            
            # البحث عن تطابق
            color_match = None
            for i, avail_color in enumerate(available_colors_normalized):
                if normalized_color in avail_color or avail_color in normalized_color:
                    color_match = available_colors[i]
                    break
            
            if color_match:
                # إضافة العنصر باللون المحدد
                memory_system.add_furniture(pending_item, color_match)
                response = f"✅ **تمت الإضافة بنجاح!**\n\n🪑 **{pending_item}** باللون **{color_match}** تم إضافته.\n\n"
                response += get_follow_up_message()
                # مسح حالة الانتظار
                session_state = {"pending_action": None, "pending_item": None, "pending_color": None}
            else:
                # اللون غير متاح
                response = f"❌ اللون **{color}** غير متاح لـ **{pending_item}**.\n\n🎨 **الألوان المتاحة:** {', '.join(available_colors)}\n\n"
                response += "💡 **جرب لون من القائمة فوق**"
                
        else:
            # لم يتم تحديد لون، نذكر المستخدم بالألوان المتاحة
            available_colors = get_available_colors(pending_item)
            response = f"🪑 **لسة منتظر اللون لـ {pending_item}**\n\n🎨 **الألوان المتاحة:** {', '.join(available_colors)}\n\n"
            response += "💬 **أختر لون من القائمة فوق**"
        
        memory_system.add_to_history("assistant", response)
        return response
    
    # --------- حالة عرض الذاكرة ----------
    if intent == "view_memory":
        added_items = memory_system.get_added_items()
        
        if added_items:
            items_list = []
            for i, item_data in enumerate(added_items, 1):
                item_desc = f"{i}. **{item_data['item']}**"
                if item_data['color']:
                    item_desc += f" - اللون: **{item_data['color']}**"
                items_list.append(item_desc)
            
            response = "🪑 **القطع اللى ضفتها:**\n\n" + "\n".join(items_list) + "\n\n"
        else:
            response = "🪑 **مفيش قطع أثاث مضيفة حالياً.**\n\n"
            response += "💡 **جرب تضيف قطعة جديدة!**\n\n"
        
        response += get_follow_up_message()
        memory_system.add_to_history("assistant", response)
        return response
    
    # --------- حالة المساعدة ----------
    if intent == "help":
        response = "🛟 **كيف أساعدك؟**\n\n"
        response += "• 🛋️ **أضف أثاث**: 'أضف كنبة' أو 'عايز أضيف كرسي'\n"
        response += "• 🎨 **أضف بلون**: 'أضف كنبة حمراء' أو 'كرسي أزرق'\n"
        response += "• 🌈 **شوف الألوان**: 'ألوان الكنبة' أو 'الألوان للكرسي'\n"
        response += "• 🔍 **اعرض الأثاث**: 'عرض الأثاث' أو 'الموديلات'\n"
        response += "• 📋 **شوف اللى ضفت**: 'عرض اللى ضفت' أو 'قائمتي'\n"
        response += "• 🗑️ **احذف قطعة**: 'امسح الكنبة' أو 'احذف الكرسي'\n\n"
        response += "**أيهما تريد تجربه؟** 😊"
        memory_system.add_to_history("assistant", response)
        return response
    
    # --------- حالة إضافة عنصر ----------
    if intent == "add_item":
        if item:
            # إذا كان فيه لون في نفس الرسالة
            if color:
                available_colors = get_available_colors(item)
                
                # تطبيع اللون المكتشف مع الألوان المتاحة
                normalized_color = normalize_text(color)
                available_colors_normalized = [normalize_text(c) for c in available_colors]
                
                # البحث عن تطابق
                color_match = None
                for i, avail_color in enumerate(available_colors_normalized):
                    if normalized_color in avail_color or avail_color in normalized_color:
                        color_match = available_colors[i]
                        break
                
                if color_match:
                    # إضافة مباشرة بدون انتظار
                    memory_system.add_furniture(item, color_match)
                    response = f"✅ **تمت الإضافة بنجاح!**\n\n🪑 **{item}** باللون **{color_match}** تم إضافته.\n\n"
                    response += get_follow_up_message()
                    session_state = {"pending_action": None, "pending_item": None, "pending_color": None}
                else:
                    available_colors = get_available_colors(item)
                    if available_colors:
                        response = f"❌ اللون **{color}** مش متاح لـ **{item}**.\n\n🎨 **الألوان المتاحة:** {', '.join(available_colors)}\n\n"
                        response += "💡 **جرب تضيف اللون من غير تحديد لون الأول**"
                        # ننتقل لحالة انتظار اللون
                        session_state["pending_action"] = "awaiting_color"
                        session_state["pending_item"] = item
                    else:
                        response = f"🪑 **{item}** مافيش ألوان محددة له.\n\n"
                        response += get_follow_up_message()
            else:
                # لا يوجد لون، نطلب اللون
                session_state["pending_action"] = "awaiting_color"
                session_state["pending_item"] = item
                available_colors = get_available_colors(item)
                
                if available_colors:
                    response = f"🪑 **ممتاز! عايز تضيف {item} بإيه لون؟**\n\n🎨 **الألوان المتاحة:** {', '.join(available_colors)}\n\n"
                    response += "💬 **اختر لون من القائمة فوق**"
                else:
                    response = f"🪑 **تم اختيار {item}**، لكن مافيش ألوان محددة له.\n\n"
                    response += get_follow_up_message()
        else:
            response = "🪑 **عايز تضيف إيه؟**\n\n"
            response += "• 🛋️ كنبة\n• 💺 كرسي\n• 🪑 ترابيزة\n\n"
            response += "**اختر نوع الأثاث** 👆"
        
        memory_system.add_to_history("assistant", response)
        return response
    
    # --------- حالة حذف عنصر ----------
    if intent == "remove_item":
        if item:
            added_items = memory_system.get_added_items()
            item_found = any(f["item"] == item for f in added_items)
            
            if item_found:
                memory_system.remove_furniture(item)
                response = f"✅ **تم مسح {item} من القائمة.**\n\n"
                response += get_follow_up_message()
            else:
                response = f"❌ **مفيش {item} في القائمة علشان امسحو.**\n\n"
                response += get_follow_up_message()
        else:
            response = "🪑 **عايز تمسح إيه؟**\n\n"
            response += "• امسح الكنبة 🛋️\n• احذف الكرسي 💺\n• شيل الترابيزة 🪑\n\n"
            response += "**حدد القطعة اللي عايز تمسحها**"
        memory_system.add_to_history("assistant", response)
        return response
    
    # --------- حالة عرض الألوان ----------
    if intent == "show_colors":
        if item:
            available_colors = get_available_colors(item)
            if available_colors:
                response = f"🎨 **الألوان المتاحة لـ {item}:**\n\n{', '.join(available_colors)}\n\n"
                response += f"💡 **جرب تقول 'أضف {item}' وتختار اللون**"
            else:
                response = f"❌ **مفيش ألوان محددة لـ {item}.**\n\n"
                response += get_follow_up_message()
        else:
            # إذا طلب الألوان بدون تحديد العنصر
            response = "🎨 **عايز تعرف ألوان إيه؟**\n\n"
            response += "• 'ألوان الكنبة' 🛋️\n"
            response += "• 'الألوان للكرسي' 💺\n" 
            response += "• 'ألوان الترابيزة' 🪑\n\n"
            response += "**اختر نوع الأثاث** 👆"
        
        memory_system.add_to_history("assistant", response)
        return response
    
    # --------- حالة عرض الأثاث ----------
    if intent == "show_furniture":
        if furniture:
            items_list = []
            for itm, info in furniture.items():
                models = [m['name'] for m in info.get("models", [])]
                items_list.append(f"• **{itm}** - الموديلات: {', '.join(models)}")
            response = "🪑 **الأثاث المتاح:**\n\n" + "\n".join(items_list) + "\n\n"
            response += "💡 **اختر قطعة وعايز تعرف ألوانها أو تضيفها!**"
        else:
            response = "❌ **مفيش بيانات أثاث.**\n\n"
            response += get_follow_up_message()
        memory_system.add_to_history("assistant", response)
        return response
    
    # --------- إذا لم يفهم ----------
    response = "🤔 **مقدرش افهم. جرب واحد من:**\n\n"
    response += "• 🛋️ 'أضف كنبة حمراء'\n"
    response += "• 🎨 'ألوان الكرسي'\n" 
    response += "• 🔍 'عرض الأثاث'\n"
    response += "• 🛟 'المساعدة'\n\n"
    response += "**أيهما تريد؟** 😊"
    memory_system.add_to_history("assistant", response)
    return response

# ================================
# تأثير الكتابة البطيئة
# ================================
def delayed_typing(text):
    if not text:
        yield ""
        return
        
    displayed = ""
    for char in text:
        displayed += char
        yield displayed
        time.sleep(0.02)

# ================================
# واجهة Gradio
# ================================
def chat_fn(message, chat_history):
    """دالة المحادثة الرئيسية"""
    global first_message
    
    try:
        # إذا كانت أول رسالة، أرسل رسالة الترحيب
        if first_message and (not chat_history or len(chat_history) == 0):
            first_message = False
            welcome_msg = get_welcome_message()
            
            if not chat_history:
                chat_history = []
                
            # تأثير الكتابة البطيئة للترحيب
            full_welcome = ""
            for partial in delayed_typing(welcome_msg):
                full_welcome = partial
                yield [{"role": "assistant", "content": full_welcome}]
            
            chat_history.append({"role": "assistant", "content": welcome_msg})
            yield chat_history
            return
        
        # معالجة رسالة المستخدم العادية
        response = chatbot_response(message)
        
        if not chat_history:
            chat_history = []
            
        # إضافة رسالة المستخدم
        chat_history.append({"role": "user", "content": message})
        
        # تأثير الكتابة البطيئة
        full_response = ""
        for partial in delayed_typing(response):
            full_response = partial
            yield chat_history + [{"role": "assistant", "content": full_response}]
            
        # إضافة الرد النهائي
        chat_history.append({"role": "assistant", "content": response})
        yield chat_history
        
    except Exception as e:
        print(f"❌ خطأ في المحادثة: {e}")
        error_msg = "❌ حدث خطأ. حاول مرة أخرى."
        if not chat_history:
            chat_history = []
        chat_history.append({"role": "user", "content": message})
        chat_history.append({"role": "assistant", "content": error_msg})
        yield chat_history

def clear_chat():
    """مسح المحادثة"""
    global session_state, memory_system, first_message
    session_state = {"pending_action": None, "pending_item": None, "pending_color": None}
    memory_system = MemorySystem()
    first_message = True
    return []

# ================================
# إنشاء الواجهة
# ================================
with gr.Blocks(theme=gr.themes.Soft(), title="مساعد الأثاث الذكي") as demo:
    gr.Markdown("# 🪑 مساعد الأثاث الذكي")
    gr.Markdown("### مرحباً بك في عالم الأثاث الرائع! 🎉")
    
    with gr.Row():
        chatbot = gr.Chatbot(
            label="المحادثة",
            type="messages",
            height=500,
            show_copy_button=True,
            placeholder="اكتب رسالتك هنا...",
            bubble_full_width=False
        )
    
    with gr.Row():
        msg = gr.Textbox(
            label="رسالتك",
            placeholder="جرب: أضف كنبة حمراء، ألوان الكرسي، عرض اللى ضفت...",
            scale=4,
            max_lines=2,
            container=False
        )
    
    with gr.Row():
        submit_btn = gr.Button("إرسال 🚀", variant="primary", size="lg")
        clear_btn = gr.Button("🔄 جديد", size="lg")
    
    with gr.Row():
        gr.Markdown("### ⚡ إجراءات سريعة")
    
    with gr.Row():
        show_btn = gr.Button("🪑 عرض الأثاث")
        sofa_colors_btn = gr.Button("🎨 ألوان الكنبة")
        chair_colors_btn = gr.Button("💺 ألوان الكرسي")
        table_colors_btn = gr.Button("🪑 ألوان الترابيزة")
    
    with gr.Row():
        help_btn = gr.Button("🛟 المساعدة")
        memory_btn = gr.Button("📋 اللى ضفت")
        add_sofa_btn = gr.Button("🛋️ أضف كنبة")
    
    # تخزين حالة المحادثة
    chat_state = gr.State([])
    
    # الأحداث الرئيسية
    def handle_message(message, history):
        for updated_history in chat_fn(message, history):
            yield updated_history
    
    submit_btn.click(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    msg.submit(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    clear_btn.click(
        fn=clear_chat,
        outputs=[chat_state]
    ).then(lambda: None, outputs=[chatbot])
    
    # الأزرار السريعة
    show_btn.click(
        fn=lambda: "عرض الأثاث",
        outputs=[msg]
    ).then(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    sofa_colors_btn.click(
        fn=lambda: "ألوان الكنبة",
        outputs=[msg]
    ).then(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    chair_colors_btn.click(
        fn=lambda: "ألوان الكرسي",
        outputs=[msg]
    ).then(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    table_colors_btn.click(
        fn=lambda: "ألوان الترابيزة",
        outputs=[msg]
    ).then(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    help_btn.click(
        fn=lambda: "المساعدة",
        outputs=[msg]
    ).then(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    memory_btn.click(
        fn=lambda: "عرض اللى ضفت",
        outputs=[msg]
    ).then(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])
    
    add_sofa_btn.click(
        fn=lambda: "أضف كنبة",
        outputs=[msg]
    ).then(
        fn=handle_message,
        inputs=[msg, chat_state],
        outputs=[chatbot]
    ).then(lambda: "", outputs=[msg])

# تشغيل الواجهة
print("🚀 جاري تشغيل الواجهة...")
demo.launch(share=True, inbrowser=True)