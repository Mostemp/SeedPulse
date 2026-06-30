class SeedVariety {
  final int id;
  final String name;
  final String type;
  final String description;
  final int daysToMaturity;
  final String yieldPotential;
  final List<String> features;

  SeedVariety({
    required this.id,
    required this.name,
    required this.type,
    required this.description,
    required this.daysToMaturity,
    required this.yieldPotential,
    required this.features,
  });

  factory SeedVariety.fromJson(Map<String, dynamic> json) {
    var featuresFromJson = json['features'];
    List<String> featuresList = [];
    if (featuresFromJson != null) {
      featuresList = List<String>.from(featuresFromJson);
    }

    return SeedVariety(
      id: json['id'] ?? 0,
      name: json['name'] ?? '',
      type: json['type'] ?? '',
      description: json['description'] ?? '',
      daysToMaturity: json['days_to_maturity'] ?? 0,
      yieldPotential: json['yield_potential'] ?? '',
      features: featuresList,
    );
  }
}
