import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/api_service.dart';

class AuthProvider extends ChangeNotifier {
  bool _isAuthenticated = false;
  String _phone = '';
  String _name = '';
  String _location = '';
  String? _seedVariety;
  String _language = 'ENG'; // ENG, SHO, NDE

  bool get isAuthenticated => _isAuthenticated;
  String get phone => _phone;
  String get name => _name;
  String get location => _location;
  String? get seedVariety => _seedVariety;
  String get language => _language;

  AuthProvider() {
    _loadSessionFromCache();
  }

  Future<void> _loadSessionFromCache() async {
    final prefs = await SharedPreferences.getInstance();
    _phone = prefs.getString('sp_phone') ?? '';
    _name = prefs.getString('sp_name') ?? '';
    _location = prefs.getString('sp_location') ?? '';
    _seedVariety = prefs.getString('sp_variety');
    _language = prefs.getString('sp_language') ?? 'ENG';
    _isAuthenticated = _phone.isNotEmpty;
    notifyListeners();
  }

  Future<Map<String, dynamic>> register({
    required String phone,
    required String name,
    required String location,
    String? seedVariety,
    required String language,
  }) async {
    try {
      final res = await ApiService.registerFarmer(
        phone: phone,
        name: name,
        location: location,
        seedVariety: seedVariety,
        language: language,
      );

      if (res['success'] == true) {
        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('sp_phone', phone);
        await prefs.setString('sp_name', name);
        await prefs.setString('sp_location', location);
        if (seedVariety != null) {
          await prefs.setString('sp_variety', seedVariety);
        } else {
          await prefs.remove('sp_variety');
        }
        await prefs.setString('sp_language', language);

        _phone = phone;
        _name = name;
        _location = location;
        _seedVariety = seedVariety;
        _language = language;
        _isAuthenticated = true;
        
        notifyListeners();
        return {'success': true};
      }
      return {'success': false, 'message': res['message'] ?? 'Registration failed.'};
    } catch (e) {
      return {'success': false, 'message': 'Network error: Server unreachable.'};
    }
  }

  Future<void> logout() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.clear();
    
    _phone = '';
    _name = '';
    _location = '';
    _seedVariety = null;
    _language = 'ENG';
    _isAuthenticated = false;
    
    notifyListeners();
  }
}
