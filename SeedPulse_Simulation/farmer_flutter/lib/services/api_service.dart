import 'dart:convert';
import 'package:http/http.dart' as http;
import '../core/constants.dart';
import '../models/seed_variety.dart';
import '../models/order.dart';
import '../models/price.dart';

class ApiService {
  static const String baseUrl = AppConstants.apiBaseUrl;

  static Future<Map<String, dynamic>> registerFarmer({
    required String phone,
    required String name,
    required String location,
    String? seedVariety,
    required String language,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/register'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'phone': phone,
        'name': name,
        'location': location,
        'seed_variety': seedVariety,
        'language': language,
      }),
    );
    return jsonDecode(response.body);
  }

  static Future<List<SeedVariety>> fetchVarieties() async {
    final response = await http.get(Uri.parse('$baseUrl/varieties'));
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      if (data['success'] == true) {
        return (data['varieties'] as List)
            .map((item) => SeedVariety.fromJson(item))
            .toList();
      }
    }
    throw Exception('Failed to load seed varieties');
  }

  static Future<List<Map<String, dynamic>>> fetchDepots() async {
    final response = await http.get(Uri.parse('$baseUrl/depots'));
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      if (data['success'] == true) {
        return List<Map<String, dynamic>>.from(data['depots']);
      }
    }
    throw Exception('Failed to load depots');
  }

  static Future<List<MarketPrice>> fetchMarketPrices() async {
    final response = await http.get(Uri.parse('$baseUrl/market-prices'));
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      if (data['success'] == true) {
        return (data['prices'] as List)
            .map((item) => MarketPrice.fromJson(item))
            .toList();
      }
    }
    throw Exception('Failed to load market prices');
  }

  static Future<Map<String, dynamic>> submitOrder(SeedOrder order) async {
    final response = await http.post(
      Uri.parse('$baseUrl/orders'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(order.toJson()),
    );
    return jsonDecode(response.body);
  }

  static Future<Map<String, dynamic>> submitCallbackRequest({
    required String phone,
    required String category,
    required String details,
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/callback'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'phone': phone,
        'category': category,
        'details': details,
      }),
    );
    return jsonDecode(response.body);
  }

  static Future<String> chatWithAdvisor(String query, String phone, String? varietyName) async {
    final response = await http.post(
      Uri.parse('$baseUrl/chat'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'phone': phone,
        'query': query,
        'variety_name': varietyName,
      }),
    );
    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      if (data['success'] == true) {
        return data['response'];
      }
    }
    return 'Error connecting to AI advisor. Ndapota edzai zvakare.';
  }
}
