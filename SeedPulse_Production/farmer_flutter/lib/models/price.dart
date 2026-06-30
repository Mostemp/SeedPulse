class MarketPrice {
  final int id;
  final String commodity;
  final double priceUsdTonne;
  final String trend;
  final String updatedAt;

  MarketPrice({
    required this.id,
    required this.commodity,
    required this.priceUsdTonne,
    required this.trend,
    required this.updatedAt,
  });

  factory MarketPrice.fromJson(Map<String, dynamic> json) {
    return MarketPrice(
      id: json['id'] ?? 0,
      commodity: json['commodity'] ?? '',
      priceUsdTonne: (json['price_usd_tonne'] ?? 0.0).toDouble(),
      trend: json['trend'] ?? 'STABLE',
      updatedAt: json['updated_at'] ?? '',
    );
  }
}
