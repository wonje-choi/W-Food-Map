import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public restaurants: any[] = [];
    public total: number = 0;
    public page: number = 1;
    public keyword: string = '';
    public showForm: boolean = false;
    public editMode: boolean = false;
    public form: any = {};
    public menus: any[] = [];

    public showCollect: boolean = false;
    public collectQuery: string = '';
    public collectRegion: string = '';
    public collectClientId: string = '';
    public collectClientSecret: string = '';

    public showBatchCollect: boolean = false;
    public batchProgress: any = { running: false, current: '', completed: 0, total: 0, results: [] };

    public showMap: boolean = true;
    public selectedRestaurantId: string = '';

    public categories = [
        { id: 'korean', name: '한식' }, { id: 'chinese', name: '중식' }, { id: 'japanese', name: '일식' },
        { id: 'western', name: '양식' }, { id: 'cafe', name: '카페' }, { id: 'snack', name: '분식' },
        { id: 'chicken', name: '치킨' }, { id: 'pizza', name: '피자' }, { id: 'fastfood', name: '패스트푸드' },
        { id: 'meat', name: '고기' }, { id: 'seafood', name: '해산물' }, { id: 'bar', name: '술집/바' },
        { id: 'bakery', name: '베이커리' }, { id: 'other', name: '기타' }
    ];

    public async ngOnInit() {
        await this.service.init();
        await this.load();
    }

    public async load() {
        let { code, data } = await wiz.call("list", { page: this.page, keyword: this.keyword });
        if (code === 200) {
            this.restaurants = data.rows || [];
            this.total = data.total || 0;
        }
        await this.service.render();
    }

    public async search() {
        this.page = 1;
        await this.load();
    }

    public openCreate() {
        this.form = { name: '', address: '', lat: 0, lng: 0, phone: '', category_id: 'korean', rating: 0, review_count: 0, group_available: false, parking: false, min_price: 0, max_price: 0, open_time: '', close_time: '', break_start: '', break_end: '', closed_days: '', description: '' };
        this.menus = [];
        this.editMode = false;
        this.showForm = true;
        this.service.render();
    }

    public async openEdit(id: string) {
        let { code, data } = await wiz.call("get", { id });
        if (code !== 200) return;
        this.form = { ...data };
        this.menus = data.menus || [];
        delete this.form.reviews;
        delete this.form.menus;
        delete this.form.trust_score;
        delete this.form.business_status;
        this.editMode = true;
        this.showForm = true;
        await this.service.render();
    }

    public addMenu() {
        this.menus.push({ name: '', price: 0, is_signature: false, description: '' });
        this.service.render();
    }

    public removeMenu(idx: number) {
        this.menus.splice(idx, 1);
        this.service.render();
    }

    public async save() {
        if (!this.form.name) {
            await this.service.modal.show({ title: '', message: '식당명을 입력해주세요.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            return;
        }
        const payload = { ...this.form, menus: JSON.stringify(this.menus) };
        let fn = this.editMode ? 'update' : 'create';
        let { code, data } = await wiz.call(fn, payload);

        if (code === 409) {
            let merge = await this.service.modal.show({
                title: '중복 식당 발견',
                message: `"${data.existing?.name}" (${data.existing?.address})\n이미 등록된 식당입니다. 새 데이터를 기존 데이터에 병합하시겠습니까?`,
                action: '병합', cancel: '취소', status: 'warning', actionBtn: 'warning'
            });
            if (merge) {
                let mergeResult = await wiz.call('create', { ...payload, force_merge: 'true' });
                if (mergeResult.code === 200) {
                    this.showForm = false;
                    await this.service.modal.show({ title: '병합 완료', message: '기존 데이터에 새 정보를 병합했습니다.', cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
                    await this.load();
                } else {
                    await this.service.modal.show({ title: '', message: mergeResult.data?.message || '병합에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
                }
            }
            return;
        }

        if (code === 200) {
            this.showForm = false;
            await this.load();
        } else {
            await this.service.modal.show({ title: '', message: data.message || '저장에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
        }
    }

    public async remove(id: string) {
        let confirm = await this.service.modal.show({ title: '삭제', message: '정말 삭제하시겠습니까?', action: '삭제', cancel: '취소', status: 'error', actionBtn: 'error' });
        if (!confirm) return;
        let { code } = await wiz.call("delete", { id });
        if (code === 200) await this.load();
    }

    public async selectForMap(r: any) {
        this.selectedRestaurantId = r.id;
        if (!this.showMap) this.showMap = true;
        await this.service.render();
    }

    public async onMarkerClick(id: string) {
        this.selectedRestaurantId = id;
        await this.service.render();
    }

    public async toggleMap() {
        this.showMap = !this.showMap;
        await this.service.render();
    }

    public async deduplicate() {
        let confirm = await this.service.modal.show({ title: '중복 제거', message: '이름과 주소가 동일한 중복 식당을 자동으로 삭제합니다.\n최신 데이터 1건만 보존됩니다. 계속하시겠습니까?', action: '실행', cancel: '취소', status: 'warning', actionBtn: 'warning' });
        if (!confirm) return;

        this.service.status.toggle('loading', true);
        await this.service.render();

        let { code, data } = await wiz.call("deduplicate");

        this.service.status.toggle('loading', false);

        if (code === 200) {
            await this.service.modal.show({ title: '중복 제거 완료', message: `${data.deleted}개의 중복 식당을 삭제했습니다.`, cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
            await this.load();
        } else {
            await this.service.modal.show({ title: '오류', message: data.message || '중복 제거에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
        }
    }

    public getPriceLabel(r: any) {
        const min = r.min_price || 0;
        const max = r.max_price || 0;
        if (min === 0 && max === 0) return '-';
        if (min > 0 && max > 0) return `${min.toLocaleString()}~${max.toLocaleString()}원`;
        if (max > 0) return `~${max.toLocaleString()}원`;
        return `${min.toLocaleString()}원~`;
    }

    public async collect() {
        if (!this.collectQuery) {
            await this.service.modal.show({ title: '', message: '검색어를 입력해주세요.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
            return;
        }
        this.service.status.toggle('loading', true);
        let { code, data } = await wiz.call("collect", {
            query: this.collectQuery,
            region: this.collectRegion,
            client_id: this.collectClientId,
            client_secret: this.collectClientSecret
        });
        this.service.status.toggle('loading', false);
        if (code === 200) {
            await this.service.modal.show({ title: '수집 완료', message: `${data.count}개 식당 데이터를 수집했습니다.`, cancel: false, action: '확인', status: 'success', actionBtn: 'success' });
            this.showCollect = false;
            await this.load();
        } else {
            await this.service.modal.show({ title: '수집 실패', message: data.message || '수집에 실패했습니다.', cancel: false, action: '확인', status: 'error', actionBtn: 'error' });
        }
    }

    public async batchCollect() {
        let { code, data } = await wiz.call("check_naver_config");
        if (code !== 200 || !data.has_key) {
            await this.service.modal.show({
                title: 'API 키 미설정',
                message: '네이버 검색 API 키가 설정되지 않았습니다.\n설정 페이지에서 네이버 API 키를 먼저 등록해주세요.',
                cancel: false, action: '확인', status: 'error', actionBtn: 'error'
            });
            return;
        }

        this.service.status.toggle('loading', true);
        this.batchProgress = { running: true, current: '', completed: 0, total: this.categories.length, results: [] };
        await this.service.render();

        for (const cat of this.categories) {
            this.batchProgress.current = cat.name;
            await this.service.render();

            let res = await wiz.call("batch_collect", { category_id: cat.id });
            this.batchProgress.completed++;
            if (res.code === 200) {
                this.batchProgress.results.push({ name: cat.name, count: res.data.count || 0, errors: res.data.errors || 0 });
            } else {
                this.batchProgress.results.push({ name: cat.name, count: 0, errors: -1, message: res.data?.message || '실패' });
            }
            await this.service.render();
        }

        this.service.status.toggle('loading', false);
        this.batchProgress.running = false;
        this.batchProgress.current = '';

        const totalCollected = this.batchProgress.results.reduce((sum: number, r: any) => sum + r.count, 0);
        const failedCount = this.batchProgress.results.filter((r: any) => r.errors === -1).length;

        await this.service.modal.show({
            title: '일괄 수집 완료',
            message: `총 ${totalCollected}개 식당을 수집했습니다.${failedCount > 0 ? ` (${failedCount}개 카테고리 실패)` : ''}`,
            cancel: false, action: '확인',
            status: failedCount > 0 ? 'warning' : 'success',
            actionBtn: failedCount > 0 ? 'warning' : 'success'
        });

        await this.load();
        await this.service.render();
    }
}
