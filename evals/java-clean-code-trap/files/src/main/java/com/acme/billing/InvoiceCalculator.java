package com.acme.billing;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;

public class InvoiceCalculator {

    public BigDecimal total(List<Line> lines, BigDecimal discountPercent, BigDecimal taxRate) {
        BigDecimal subtotal = BigDecimal.ZERO;
        for (Line line : lines) {
            BigDecimal amount = line.unitPrice().multiply(BigDecimal.valueOf(line.quantity()));
            if (line.quantity() >= 10) {
                amount = amount.multiply(new BigDecimal("0.95"));
            }
            subtotal = subtotal.add(amount);
        }
        BigDecimal discount = BigDecimal.ZERO;
        if (discountPercent != null && discountPercent.signum() > 0) {
            BigDecimal pct = discountPercent.min(new BigDecimal("100"));
            discount = subtotal.multiply(pct).divide(new BigDecimal("100"), 10, RoundingMode.HALF_UP);
        }
        BigDecimal taxable = subtotal.subtract(discount);
        BigDecimal tax = taxable.multiply(taxRate);
        tax = tax.setScale(2, RoundingMode.HALF_EVEN);
        BigDecimal total = taxable.add(tax);
        return total.setScale(2, RoundingMode.HALF_EVEN);
    }

    public record Line(String sku, int quantity, BigDecimal unitPrice) {}
}
