import 'package:flutter/material.dart';

class AppConstants {
  // Production server URL (Uses local emulator loopback as default fallback)
  static const String apiBaseUrl = 'http://10.0.2.2:5000/api';

  // Seed Co Harmonious Branding Palette
  static const Color primaryGreen = Color(0xFF10B981);
  static const Color secondaryYellow = Color(0xFFF59E0B);
  static const Color bgDark = Color(0xFF0F172A);
  static const Color cardDark = Color(0xFF1E293B);

  // Localized Application UI Copy dictionary
  static const Map<String, Map<String, String>> localizedText = {
    'ENG': {
      'welcome': 'Welcome Farmer!',
      'intro': 'Connect directly to Seed Co for AI advisory, live prices, and seed orders.',
      'reg_btn': 'Register & Enter App',
      'label_phone': 'Phone Number',
      'label_name': 'Full Name',
      'label_location': 'District / Location',
      'label_variety': 'Planted Variety',
      'label_lang': 'Preferred Language',
      'menu_chat': 'AI Advisor',
      'menu_chat_sub': 'Agronomy Chat',
      'menu_order': 'Seed Shop',
      'menu_order_sub': 'Order Seeds',
      'menu_prices': 'Market Prices',
      'menu_prices_sub': 'Live Commodities',
      'menu_callback': 'Request Call',
      'menu_callback_sub': 'Agronomist Callback',
      'label_logout': 'Logout',
      'label_bulletin': 'SEED CO BULLETIN',
      'placeholder_query': 'e.g. How to plant SC608?'
    },
    'SHO': {
      'welcome': 'Tikugamuchirai Murimi!',
      'intro': 'Batanidzwai neSeed Co kuti muwane mazano eAI, mitengo yeZvirimwa, uye kuhodha mbeu.',
      'reg_btn': 'Nyoresa Zita rako',
      'label_phone': 'Nhamba yeRunhare',
      'label_name': 'Zita rakazara',
      'label_location': 'Dunhu / Ruwa',
      'label_variety': 'Mbeu yakadyarwa',
      'label_lang': 'Mutauro waunoda',
      'menu_chat': 'Mazano (AI)',
      'menu_chat_sub': 'Bvunza Nyanzvi',
      'menu_order': 'Kuhodha Mbeu',
      'menu_order_sub': 'Tenga Zviri Nyore',
      'menu_prices': 'Mitengo yezvirimwa',
      'menu_prices_sub': 'Tarisa Mitengo',
      'menu_callback': 'Kumbira Runhare',
      'menu_callback_sub': 'Kufonerwa neMupurisa',
      'label_logout': 'Buda',
      'label_bulletin': 'CHIZIVISO CHE SEED CO',
      'placeholder_query': 'Kunyora: Ndodyara sei SC608?'
    },
    'NDE': {
      'welcome': 'Wamukelekile Umlimi!',
      'intro': 'Xhumana leSeed Co ukuze uthole amathiphu weAI, intengo yezilimo, lokoda imbeu.',
      'reg_btn': 'Bhalisa Lapha',
      'label_phone': 'Inombolo yocingo',
      'label_name': 'Ibizo lakho',
      'label_location': 'Isigaba / Indawo',
      'label_variety': 'Imbeu oyigubheleyo',
      'label_lang': 'Ulimi olukhethayo',
      'menu_chat': 'AI Advisory',
      'menu_chat_sub': 'Xoxa Lempurisa',
      'menu_order': 'Oda Imbeu',
      'menu_order_sub': 'Thenga Imbeu',
      'menu_prices': 'Intengo yezilimo',
      'menu_prices_sub': 'Khangela intengo',
      'menu_callback': 'Cela Ucingo',
      'menu_callback_sub': 'Ucingo Lomlondolozi',
      'label_logout': 'Phuma',
      'label_bulletin': 'UMBIKO WE SEED CO',
      'placeholder_query': 'Isibonelo: Ngiplanting njani i-SC608?'
    }
  };
}
