package com.divija.ai_shortage_prediction_system.entity;

import jakarta.persistence.*;

@Entity
@Table(name = "commodities")
public class Commodity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String commodityName;

    @Column(nullable = false)
    private String category;

    private String unit;

    private String description;

    public Commodity() {
    }

    public Commodity(Long id, String commodityName, String category, String unit, String description) {
        this.id = id;
        this.commodityName = commodityName;
        this.category = category;
        this.unit = unit;
        this.description = description;
    }

    public Long getId() {
        return id;
    }

    public String getCommodityName() {
        return commodityName;
    }

    public void setCommodityName(String commodityName) {
        this.commodityName = commodityName;
    }

    public String getCategory() {
        return category;
    }

    public void setCategory(String category) {
        this.category = category;
    }

    public String getUnit() {
        return unit;
    }

    public void setUnit(String unit) {
        this.unit = unit;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }
}
