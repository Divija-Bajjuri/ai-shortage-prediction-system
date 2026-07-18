package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.DemandHistory;
import com.divija.ai_shortage_prediction_system.service.DemandHistoryService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/demand-history")
@CrossOrigin(origins = "*")
public class DemandHistoryController {

    @Autowired
    private DemandHistoryService demandHistoryService;

    @PostMapping
    public DemandHistory addDemandHistory(@RequestBody DemandHistory demandHistory) {
        return demandHistoryService.addDemandHistory(demandHistory);
    }

    @GetMapping
    public List<DemandHistory> getAllDemandHistory() {
        return demandHistoryService.getAllDemandHistory();
    }

    @GetMapping("/{id}")
    public Optional<DemandHistory> getDemandHistoryById(@PathVariable Long id) {
        return demandHistoryService.getDemandHistoryById(id);
    }

    @GetMapping("/commodity/{commodityId}")
    public List<DemandHistory> getDemandHistoryByCommodity(@PathVariable Long commodityId) {
        return demandHistoryService.getDemandHistoryByCommodity(commodityId);
    }

    @GetMapping("/state/{stateId}")
    public List<DemandHistory> getDemandHistoryByState(@PathVariable Long stateId) {
        return demandHistoryService.getDemandHistoryByState(stateId);
    }

    @GetMapping("/district/{districtId}")
    public List<DemandHistory> getDemandHistoryByDistrict(@PathVariable Long districtId) {
        return demandHistoryService.getDemandHistoryByDistrict(districtId);
    }

    @GetMapping("/date/{date}")
    public List<DemandHistory> getDemandHistoryByDate(@PathVariable LocalDate date) {
        return demandHistoryService.getDemandHistoryByDate(date);
    }

    @GetMapping("/commodity/{commodityId}/state/{stateId}")
    public List<DemandHistory> getDemandHistoryByCommodityAndState(
            @PathVariable Long commodityId,
            @PathVariable Long stateId) {
        return demandHistoryService.getDemandHistoryByCommodityAndState(commodityId, stateId);
    }

    @PutMapping("/{id}")
    public DemandHistory updateDemandHistory(
            @PathVariable Long id,
            @RequestBody DemandHistory demandHistory) {

        return demandHistoryService.updateDemandHistory(id, demandHistory);
    }

    @DeleteMapping("/{id}")
    public String deleteDemandHistory(@PathVariable Long id) {
        demandHistoryService.deleteDemandHistory(id);
        return "Demand History deleted successfully.";
    }
}