package com.divija.ai_shortage_prediction_system.service;

import com.divija.ai_shortage_prediction_system.entity.Commodity;
import com.divija.ai_shortage_prediction_system.repository.CommodityRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class CommodityService {

    @Autowired
    private CommodityRepository commodityRepository;

    // Add a new commodity
    public Commodity addCommodity(Commodity commodity) {
        return commodityRepository.save(commodity);
    }

    // Get all commodities
    public List<Commodity> getAllCommodities() {
        return commodityRepository.findAll();
    }

    // Get commodity by ID
    public Optional<Commodity> getCommodityById(Long id) {
        return commodityRepository.findById(id);
    }

    // Update commodity
    public Commodity updateCommodity(Long id, Commodity updatedCommodity) {

        Optional<Commodity> existingCommodity = commodityRepository.findById(id);

        if (existingCommodity.isPresent()) {

            Commodity commodity = existingCommodity.get();

            commodity.setCommodityName(updatedCommodity.getCommodityName());
            commodity.setCategory(updatedCommodity.getCategory());
            commodity.setUnit(updatedCommodity.getUnit());
            commodity.setDescription(updatedCommodity.getDescription());

            return commodityRepository.save(commodity);
        }

        return null;
    }

    // Delete commodity
    public void deleteCommodity(Long id) {
        commodityRepository.deleteById(id);
    }
}