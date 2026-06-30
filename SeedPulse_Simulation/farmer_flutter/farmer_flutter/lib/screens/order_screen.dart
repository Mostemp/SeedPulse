import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../models/order.dart';
import '../models/seed_variety.dart';
import '../core/constants.dart';

class OrderScreen extends StatefulWidget {
  final String farmerPhone;

  const OrderScreen({
    super.key,
    required this.farmerPhone,
  });

  @override
  State<OrderScreen> createState() => _OrderScreenState();
}

class _OrderScreenState extends State<OrderScreen> {
  final _formKey = GlobalKey<FormState>();
  final _qtyController = TextEditingController(text: '10');

  List<SeedVariety> _varieties = [];
  List<Map<String, dynamic>> _depots = [];

  String? _selectedVariety;
  String? _selectedDepot;
  Map<String, dynamic>? _selectedDepotData;

  bool _isLoadingData = true;
  bool _isSubmitting = false;

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  void _loadData() async {
    try {
      final vars = await ApiService.fetchVarieties();
      final deps = await ApiService.fetchDepots();
      setState(() {
        _varieties = vars;
        _depots = deps;
        if (vars.isNotEmpty) _selectedVariety = vars.first.name;
        if (deps.isNotEmpty) {
          _selectedDepot = deps.first['name'];
          _selectedDepotData = deps.first;
        }
        _isLoadingData = false;
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Failed to load shop data from server.')),
      );
      setState(() => _isLoadingData = false);
    }
  }

  void _onDepotChanged(String? val) {
    if (val == null) return;
    final depot = _depots.firstWhere((d) => d['name'] == val);
    setState(() {
      _selectedDepot = val;
      _selectedDepotData = depot;
    });
  }

  void _submitOrder() async {
    if (!_formKey.currentState!.validate()) return;
    if (_selectedVariety == null || _selectedDepot == null) return;

    setState(() => _isSubmitting = true);

    final qty = int.tryParse(_qtyController.text) ?? 10;
    final order = SeedOrder(
      farmerPhone: widget.farmerPhone,
      varietyName: _selectedVariety!,
      quantity: qty,
      depotName: _selectedDepot!,
      status: 'Pending',
      createdAt: '',
    );

    try {
      final res = await ApiService.submitOrder(order);
      if (res['success'] == true) {
        _showSuccessDialog();
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(res['message'] ?? 'Failed to submit order.')),
        );
      }
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Connection error. Try again.')),
      );
    } finally {
      setState(() => _isSubmitting = false);
    }
  }

  void _showSuccessDialog() {
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (BuildContext context) {
        return AlertDialog(
          title: const Row(
            children: [
              Icon(Icons.check_circle, color: AppConstants.primaryGreen),
              SizedBox(width: 8),
              Text('Order Submitted!'),
            ],
          ),
          content: const Text(
            'Your request has been logged in Supabase. You will receive an SMS confirmation details shortly.',
          ),
          actions: [
            TextButton(
              child: const Text('Dismiss'),
              onPressed: () {
                Navigator.pop(context); // Close dialog
                Navigator.pop(context); // Return to home
              },
            ),
          ],
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF111827),
        title: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Seed Shop', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            Text('Order direct from depots', style: TextStyle(fontSize: 11, color: Color(0xFF94A3B8))),
          ],
        ),
      ),
      body: _isLoadingData
          ? const Center(child: CircularProgressIndicator())
          : Padding(
              padding: const EdgeInsets.all(16.0),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    const Text(
                      'Select your variety and nearest depot to request seed bags. You will receive SMS verification when approved.',
                      style: TextStyle(fontSize: 13, color: Color(0xFF94A3B8), height: 1.4),
                    ),
                    const SizedBox(height: 20),
                    DropdownButtonFormField<String>(
                      value: _selectedVariety,
                      decoration: const InputDecoration(
                        labelText: 'Select Seed Variety',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.grass),
                      ),
                      items: _varieties.map((v) {
                        return DropdownMenuItem(value: v.name, child: Text('${v.name} (${v.type})'));
                      }).toList(),
                      onChanged: (val) => setState(() => _selectedVariety = val),
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _qtyController,
                      keyboardType: TextInputType.number,
                      decoration: const InputDecoration(
                        labelText: 'Quantity (Bags - 25kg)',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.shopping_bag_outlined),
                      ),
                      validator: (val) {
                        if (val == null || val.isEmpty) return 'Required';
                        final num = int.tryParse(val);
                        if (num == null || num <= 0) return 'Enter valid quantity';
                        return null;
                      },
                    ),
                    const SizedBox(height: 16),
                    DropdownButtonFormField<String>(
                      value: _selectedDepot,
                      decoration: const InputDecoration(
                        labelText: 'Nearest Depot',
                        border: OutlineInputBorder(),
                        prefixIcon: Icon(Icons.storefront_rounded),
                      ),
                      items: _depots.map((d) {
                        return DropdownMenuItem(value: d['name'] as String, child: Text(d['name'] as String));
                      }).toList(),
                      onChanged: _onDepotChanged,
                    ),
                    const SizedBox(height: 16),
                    if (_selectedDepotData != null)
                      Container(
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: AppConstants.cardDark.withOpacity(0.5),
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(color: const Color(0xFF334155)),
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                const Icon(Icons.location_on, size: 16, color: AppConstants.secondaryYellow),
                                const SizedBox(width: 4),
                                Text(
                                  _selectedDepotData!['name'],
                                  style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13, color: AppConstants.secondaryYellow),
                                ),
                              ],
                            ),
                            const SizedBox(height: 6),
                            Text(
                              _selectedDepotData!['location'],
                              style: const TextStyle(fontSize: 12, color: Colors.white75),
                            ),
                            const SizedBox(height: 4),
                            Text(
                              'Phone: ${_selectedDepotData!['contact']}',
                              style: const TextStyle(fontSize: 11, color: Color(0xFF94A3B8)),
                            ),
                          ],
                        ),
                      ),
                    const Spacer(),
                    ElevatedButton(
                      onPressed: _isSubmitting ? null : _submitOrder,
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppConstants.primaryGreen,
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                      ),
                      child: _isSubmitting
                          ? const SizedBox(width: 24, height: 24, child: CircularProgressIndicator(color: Colors.white, strokeWidth: 2))
                          : const Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(Icons.shopping_basket),
                                SizedBox(width: 8),
                                Text('Submit Seed Request', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                              ],
                            ),
                    ),
                  ],
                ),
              ),
            ),
    );
  }
}
