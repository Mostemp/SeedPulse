import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../models/price.dart';
import '../core/constants.dart';

class PricesScreen extends StatefulWidget {
  const PricesScreen({super.key});

  @override
  State<PricesScreen> createState() => _PricesScreenState();
}

class _PricesScreenState extends State<PricesScreen> {
  List<MarketPrice> _prices = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadPrices();
  }

  void _loadPrices() async {
    try {
      final data = await ApiService.fetchMarketPrices();
      setState(() {
        _prices = data;
        _isLoading = false;
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Failed to load market prices from server.')),
      );
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF111827),
        title: const Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text('Live Market Feed', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            Text('Zimbabwe commodity prices', style: TextStyle(fontSize: 11, color: Color(0xFF94A3B8))),
          ],
        ),
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  const Text(
                    'Current market prices per Metric Tonne (USD). Refreshed daily to help guide your harvest timing decisions.',
                    style: TextStyle(fontSize: 12, color: Color(0xFF94A3B8), height: 1.4),
                  ),
                  const SizedBox(height: 16),
                  Expanded(
                    child: ListView.builder(
                      itemCount: _prices.length,
                      itemBuilder: (context, index) {
                        final p = _prices[index];
                        return _buildPriceItem(p);
                      },
                    ),
                  ),
                ],
              ),
            ),
    );
  }

  Widget _buildPriceItem(MarketPrice p) {
    IconData trendIcon = Icons.remove;
    Color trendColor = const Color(0xFF9CA3AF);
    Color trendBg = const Color(0xFF9CA3AF).withOpacity(0.15);

    if (p.trend == 'UP') {
      trendIcon = Icons.trending_up_rounded;
      trendColor = AppConstants.primaryGreen;
      trendBg = AppConstants.primaryGreen.withOpacity(0.15);
    } else if (p.trend == 'DOWN') {
      trendIcon = Icons.trending_down_rounded;
      trendColor = const Color(0xFFEF4444);
      trendBg = const Color(0xFFEF4444).withOpacity(0.15);
    }

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: AppConstants.cardDark,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFF334155)),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.between,
        children: [
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                p.commodity,
                style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14, color: Colors.white),
              ),
              const SizedBox(height: 4),
              Text(
                'Refreshed: ${p.updatedAt}',
                style: const TextStyle(fontSize: 10, color: Color(0xFF94A3B8)),
              ),
            ],
          ),
          Row(
            children: [
              Text(
                '\$${p.priceUsdTonne.toStringAsFixed(2)}',
                style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Colors.white, fontFamily: 'Outfit'),
              ),
              const SizedBox(width: 8),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
                decoration: BoxDecoration(
                  color: trendBg,
                  borderRadius: BorderRadius.circular(4),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(trendIcon, size: 12, color: trendColor),
                    const SizedBox(width: 2),
                    Text(
                      p.trend,
                      style: TextStyle(color: trendColor, fontSize: 8, fontWeight: FontWeight.bold),
                    ),
                  ],
                ),
              ),
            ],
          )
        ],
      ),
    );
  }
}
