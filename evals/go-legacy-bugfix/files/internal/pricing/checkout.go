package pricing

// Checkout returns what the customer pays, in cents.
func Checkout(itemsCents []int64, code string) int64 {
	var total int64
	for _, c := range itemsCents {
		total += c
	}
	return ApplyDiscount(total, code)
}
