package com.divija.ai_shortage_prediction_system.controller;

import com.divija.ai_shortage_prediction_system.entity.District;
import com.divija.ai_shortage_prediction_system.service.DistrictService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/districts")
@CrossOrigin(origins = "*")
public class DistrictController {

    @Autowired
    private DistrictService districtService;

    // Add District
    @PostMapping
    public District addDistrict(@RequestBody District district) {
        return districtService.addDistrict(district);
    }

    // Get All Districts
    @GetMapping
    public List<District> getAllDistricts() {
        return districtService.getAllDistricts();
    }

    // Get District By ID
    @GetMapping("/{id}")
    public Optional<District> getDistrictById(@PathVariable Long id) {
        return districtService.getDistrictById(id);
    }

    // Get Districts By State
    @GetMapping("/state/{stateId}")
    public List<District> getDistrictsByState(@PathVariable Long stateId) {
        return districtService.getDistrictsByState(stateId);
    }

    // Delete District
    @DeleteMapping("/{id}")
    public String deleteDistrict(@PathVariable Long id) {
        districtService.deleteDistrict(id);
        return "District deleted successfully.";
    }
}