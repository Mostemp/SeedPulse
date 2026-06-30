class SeedOrder {
  final int? id;
  final String farmerPhone;
  final String varietyName;
  final int quantity;
  final String depotName;
  final String status;
  final String createdAt;

  SeedOrder({
    this.id,
    required this.farmerPhone,
    required this.varietyName,
    required this.quantity,
    required this.depotName,
    required this.status,
    required this.createdAt,
  });

  factory SeedOrder.fromJson(Map<String, dynamic> json) {
    return SeedOrder(
      id: json['id'],
      farmerPhone: json['farmer_phone'] ?? '',
      varietyName: json['variety_name'] ?? '',
      quantity: json['quantity'] ?? 0,
      depotName: json['depot_name'] ?? '',
      status: json['status'] ?? 'Pending',
      createdAt: json['created_at'] ?? '',
    );
  }

  Map<String, dynamic> toJson() => {
    'phone': farmerPhone,
    'variety_name': varietyName,
    'quantity': quantity,
    'depot_name': depotName,
  };
}
