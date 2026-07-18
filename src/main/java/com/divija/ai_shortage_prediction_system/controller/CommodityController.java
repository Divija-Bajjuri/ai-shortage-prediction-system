package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.Commodity;
import com.divija.ai_shortage_prediction_system.service.CommodityService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/commodities")
@CrossOrigin(origins = "*")
public class CommodityController {

    @Autowired
    private CommodityService commodityService;

    // Add Commodity
    @PostMapping
    public Commodity addCommodity(@RequestBody Commodity commodity) {
        return commodityService.addCommodity(commodity);
    }

    // Get All Commodities
    @GetMapping
    public List<Commodity> getAllCommodities() {
        return commodityService.getAllCommodities();
    }

    // Get Commodity By ID
    @GetMapping("/{id}")
    public Optional<Commodity> getCommodityById(@PathVariable Long id) {
        return commodityService.getCommodityById(id);
    }

    // Update Commodity
    @PutMapping("/{id}")
    public Commodity updateCommodity(@PathVariable Long id,
                                     @RequestBody Commodity commodity) {
        return commodityService.updateCommodity(id, commodity);
    }

    // Delete Commodity
    @DeleteMapping("/{id}")
    public String deleteCommodity(@PathVariable Long id) {

        commodityService.deleteCommodity(id);

        return "Commodity deleted successfully.";
    }
}
