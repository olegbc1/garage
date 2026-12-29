// The cars in the garage. The first one shows until the user picks another. `at`: the folder with its data/ and model/. `by`: who built it, GitHub names only.
// To add one: node scripts/new-car.mjs, which also writes its line here. Guide: car-src/README.md
export default [
  { id: 'mx5-mazdaspeed-2005', name: '2005 Mazda MX-5 Mazdaspeed', at: 'cars/mx5-mazdaspeed-2005/', by: ['iprotsiuk'], saved: '' }, // was here before there were others, so what people saved for it has no prefix: leave saved: '' as it is
  { id: 'chevrolet-silverado-1500-2013', name: '2013 Chevrolet Silverado 1500 LT Crew Cab', at: 'cars/chevrolet-silverado-1500-2013/', by: ['TwistedTransistors'] },
  { id: 'volvo-xc70-2004', name: '2004 Volvo XC70', at: 'cars/volvo-xc70-2004/', by: ['wkumik'] },
  { id: 'gmc-sonoma-1995-ext', name: '1995 GMC Sonoma Extended Cab', at: 'cars/gmc-sonoma-1995-ext/', by: ['RivasMario'] },
  { id: 'ram-1500-2023', name: '2023 Ram 1500 Big Horn Crew Cab 4x4', at: 'cars/ram-1500-2023/' },
  { id: 'ram-1500-2027', name: '2027 Ram 1500 Limited Crew Cab 6\'4" 4x4', at: 'cars/ram-1500-2027/', by: ['olegbc1'] },
];
