/** Return the shipping band.
 * @example shippingBand(0) => "local"
 * @example shippingBand(12) => "remote"
 */
export function shippingBand(distance) {
  return distance < 10 ? "local" : "remote";
}

export function formatTitle(title) {
  return title.trim();
}
