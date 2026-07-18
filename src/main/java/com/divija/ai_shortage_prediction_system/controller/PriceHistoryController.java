package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.PriceHistory;
import com.divija.ai_shortage_prediction_system.service.PriceHistoryService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/price-history")
@CrossOrigin(origins = "*")
public class PriceHistoryController {

    @Autowired
    private PriceHistoryService priceHistoryService;

    // Add Price History
    @PostMapping
    public PriceHistory addPriceHistory(@RequestBody PriceHistory priceHistory) {
        return priceHistoryService.addPriceHistory(priceHistory);
    }

    // Get All Price History
    @GetMapping
    public List<PriceHistory> getAllPriceHistory() {
        return priceHistoryService.getAllPriceHistory();
    }

    // Get Price History By ID
    @GetMapping("/{id}")
    public Optional<PriceHistory> getPriceHistoryById(@PathVariable Long id) {
        return priceHistoryService.getPriceHistoryById(id);
    }

    // Get Price History By Commodity
    @GetMapping("/commodity/{commodityId}")
    public List<PriceHistory> getPriceHistoryByCommodity(@PathVariable Long commodityId) {
        return priceHistoryService.getPriceHistoryByCommodity(commodityId);
    }

    // Get Price History By State
    @GetMapping("/state/{stateId}")
    public List<PriceHistory> getPriceHistoryByState(@PathVariable Long stateId) {
        return priceHistoryService.getPriceHistoryByState(stateId);
    }

    // Get Price History By District
    @GetMapping("/district/{districtId}")
    public List<PriceHistory> getPriceHistoryByDistrict(@PathVariable Long districtId) {
        return priceHistoryService.getPriceHistoryByDistrict(districtId);
    }

    // Get Price History By Date
    @GetMapping("/date/{date}")
    public List<PriceHistory> getPriceHistoryByDate(@PathVariable LocalDate date) {
        return priceHistoryService.getPriceHistoryByDate(date);
    }

    // Get Price History By Commodity and State
    @GetMapping("/commodity/{commodityId}/state/{stateId}")
    public List<PriceHistory> getPriceHistoryByCommodityAndState(
            @PathVariable Long commodityId,
            @PathVariable Long stateId) {
        return priceHistoryService.getPriceHistoryByCommodityAndState(commodityId, stateId);
    }

    // Update Price History
    @PutMapping("/{id}")
    public PriceHistory updatePriceHistory(@PathVariable Long id,
                                           @RequestBody PriceHistory priceHistory) {
        return priceHistoryService.updatePriceHistory(id, priceHistory);
    }

    // Delete Price History
    @DeleteMapping("/{id}")
    public String deletePriceHistory(@PathVariable Long id) {
        priceHistoryService.deletePriceHistory(id);
        return "Price History deleted successfully.";
    }
}