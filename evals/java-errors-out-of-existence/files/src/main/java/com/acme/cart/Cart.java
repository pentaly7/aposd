package com.acme.cart;

import java.util.LinkedHashMap;
import java.util.Map;

public class Cart {
    private final Map<String, Integer> quantities = new LinkedHashMap<>();

    public void add(String sku, int qty) throws InvalidQuantityException {
        if (qty <= 0) {
            throw new InvalidQuantityException("quantity must be positive: " + qty);
        }
        quantities.merge(sku, qty, Integer::sum);
    }

    public void remove(String sku) throws ItemNotInCartException {
        if (!quantities.containsKey(sku)) {
            throw new ItemNotInCartException(sku);
        }
        quantities.remove(sku);
    }

    public void decrease(String sku, int qty) throws ItemNotInCartException, InvalidQuantityException {
        Integer current = quantities.get(sku);
        if (current == null) {
            throw new ItemNotInCartException(sku);
        }
        if (qty > current) {
            throw new InvalidQuantityException("cannot remove " + qty + ", only " + current + " in cart");
        }
        if (qty == current) {
            quantities.remove(sku);
        } else {
            quantities.put(sku, current - qty);
        }
    }

    public int quantityOf(String sku) throws ItemNotInCartException {
        Integer q = quantities.get(sku);
        if (q == null) {
            throw new ItemNotInCartException(sku);
        }
        return q;
    }
}
